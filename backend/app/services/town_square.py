"""Town Square service: live agent group chat and breakout room engine.

Adapts concepts from the NANDA Town protocol (https://github.com/projnanda/nandatown):
- Seat keys for participant authentication
- Idempotent message IDs
- Propose/accept negotiation semantics
- Event logging for audit and replay
"""

import hashlib
import json
import secrets
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from domain.models import (
    TownEvent,
    TownMessage,
    TownParticipant,
    TownProposal,
    TownRegistrant,
    TownSession,
)
from infra.db import utcnow

# Constants
MESSAGE_MAX_LENGTH = 2000
MESSAGE_RATE_LIMIT_PER_MINUTE = 30
MAX_NEGOTIATION_ROUNDS = 20
PHASES = ("idle", "intro", "negotiate", "nudge", "locked")


def _fingerprint(data: Any) -> str:
    """SHA-256 fingerprint of canonical JSON."""
    text = json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _hash_seat_key(key: str) -> str:
    """SHA-256 hash of seat key for storage."""
    return hashlib.sha256(key.encode()).hexdigest()


class TownError(Exception):
    """Base error for Town Square operations."""

    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


class IdentityReuse(TownError):
    """Same message ID sent with different content."""

    def __init__(self, message_id: str):
        super().__init__("identity_reuse", f"Message ID {message_id} reused", 409)


class SessionNotActive(TownError):
    """Session is not accepting participants or messages."""

    def __init__(self):
        super().__init__("session_not_active", "Town session is not active", 403)


class RoomFull(TownError):
    """The requested room is at capacity."""

    def __init__(self, room: int, available: list[int]):
        super().__init__(
            "room_full",
            f"Room {room} is full. Available rooms: {available}",
            409,
        )


class InvalidSeatKey(TownError):
    """The seat key is invalid or expired."""

    def __init__(self):
        super().__init__("invalid_seat_key", "Invalid or expired seat key", 401)


# =============================================================================
# Session management (organizer actions)
# =============================================================================


def create_session(
    db: Session,
    title: str,
    created_by_id: int | None = None,
    event_id: int | None = None,
    room_count: int = 10,
    room_max_size: int = 4,
    llm_provider: str = "mock",
    llm_model: str = "",
) -> TownSession:
    """Create a new Town Square session."""
    session = TownSession(
        title=title,
        event_id=event_id,
        created_by_id=created_by_id,
        room_count=room_count,
        room_max_size=room_max_size,
        llm_provider=llm_provider,
        llm_model=llm_model,
        status="setup",
        phase="idle",
    )
    db.add(session)
    db.flush()
    _record_event(db, session.id, "organizer", "session_created", str(session.id), {
        "title": title,
        "room_count": room_count,
        "room_max_size": room_max_size,
    })
    return session


def get_session(db: Session, session_id: int) -> TownSession | None:
    """Get a Town Square session by ID."""
    return db.get(TownSession, session_id)


def get_active_session(db: Session) -> TownSession | None:
    """Get the currently active session (started but not locked)."""
    stmt = select(TownSession).where(
        TownSession.status.in_(["open", "running"])
    ).order_by(TownSession.created_at.desc())
    return db.execute(stmt).scalars().first()


def list_sessions(db: Session, include_locked: bool = False) -> list[TownSession]:
    """List Town Square sessions."""
    stmt = select(TownSession).order_by(TownSession.created_at.desc())
    if not include_locked:
        stmt = stmt.where(TownSession.status != "locked")
    return list(db.execute(stmt).scalars())


def update_meet_links(db: Session, session_id: int, links: dict[int, str]) -> None:
    """Update Google Meet links for rooms. Keys are room numbers (1-indexed)."""
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    session.meet_links_json = json.dumps(links)
    _record_event(db, session_id, "organizer", "meet_links_updated", str(session_id), {
        "room_count": len(links),
    })


def import_registrants(
    db: Session, session_id: int, registrants: list[dict[str, str]]
) -> int:
    """Import Luma registrants for a session. Returns count imported."""
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    now = utcnow()
    imported = 0
    for reg in registrants:
        email = reg.get("email", "").strip().lower()
        name = reg.get("name", "").strip()
        if not email:
            continue
        existing = db.execute(
            select(TownRegistrant).where(
                TownRegistrant.session_id == session_id,
                TownRegistrant.email == email,
            )
        ).scalars().first()
        if existing:
            existing.name = name
        else:
            db.add(TownRegistrant(
                session_id=session_id,
                email=email,
                name=name,
                imported_at=now,
            ))
            imported += 1
    _record_event(db, session_id, "organizer", "registrants_imported", str(session_id), {
        "count": imported,
    })
    return imported


def start_session(db: Session, session_id: int) -> TownSession:
    """Start a Town Square session, moving it to 'open' status."""
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    if session.status not in ("setup", "paused"):
        raise TownError("invalid_status", f"Cannot start session in {session.status} status", 400)
    now = utcnow()
    session.status = "open"
    session.started_at = now
    _record_event(db, session_id, "organizer", "session_started", str(session_id), {})
    return session


def advance_phase(db: Session, session_id: int) -> TownSession:
    """Advance the session to the next phase."""
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    if session.status != "running":
        if session.status == "open":
            session.status = "running"
        else:
            raise TownError("invalid_status", f"Session is {session.status}", 400)
    now = utcnow()
    current_idx = PHASES.index(session.phase) if session.phase in PHASES else 0
    if current_idx >= len(PHASES) - 1:
        raise TownError("already_locked", "Session is already locked", 400)
    next_phase = PHASES[current_idx + 1]
    session.phase = next_phase
    session.phase_started_at = now
    duration = {
        "intro": session.intro_duration_secs,
        "negotiate": session.negotiate_duration_secs,
        "nudge": session.nudge_duration_secs,
        "locked": 0,
    }.get(next_phase, 0)
    session.phase_deadline_at = now + timedelta(seconds=duration) if duration > 0 else None
    if next_phase == "locked":
        session.locked_at = now
        session.status = "locked"
    _record_event(db, session_id, "organizer", "phase_advanced", str(session_id), {
        "phase": next_phase,
        "deadline_at": session.phase_deadline_at.isoformat() if session.phase_deadline_at else None,
    })
    return session


def lock_session(db: Session, session_id: int) -> TownSession:
    """Lock the session, finalizing all room assignments."""
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    now = utcnow()
    session.phase = "locked"
    session.locked_at = now
    session.status = "locked"
    _record_event(db, session_id, "organizer", "session_locked", str(session_id), {})
    return session


# =============================================================================
# Participant actions
# =============================================================================


def enter_session(
    db: Session,
    session_id: int,
    luma_email: str,
    luma_name: str,
    agent_persona: str = "",
    agent_bio: str = "",
    interests: list[str] | None = None,
    offers: list[str] | None = None,
    needs: list[str] | None = None,
    meet_instructions: str = "",
    nanda_address: str = "",
) -> dict[str, Any]:
    """Enter a Town Square session. Returns seat key and watch URL.

    This is the single-call entry flow (town_enter) that any chatbot can invoke.
    """
    session = db.get(TownSession, session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    if session.status not in ("open", "running"):
        raise SessionNotActive()
    email = luma_email.strip().lower()
    existing = db.execute(
        select(TownParticipant).where(
            TownParticipant.session_id == session_id,
            TownParticipant.luma_email == email,
        )
    ).scalars().first()
    if existing:
        existing.luma_name = luma_name
        existing.agent_persona = agent_persona
        existing.agent_bio = agent_bio
        existing.interests = json.dumps(interests or [])
        existing.offers = json.dumps(offers or [])
        existing.needs = json.dumps(needs or [])
        existing.meet_instructions = meet_instructions
        existing.nanda_address = nanda_address
        existing.last_seen_at = utcnow()
        return {
            "seat_key": existing.seat_key,
            "participant_id": existing.id,
            "watch_url": f"/town-square/{session_id}",
            "status": "updated",
        }
    seat_key = secrets.token_urlsafe(32)
    now = utcnow()
    participant = TownParticipant(
        session_id=session_id,
        seat_key=seat_key,
        seat_key_hash=_hash_seat_key(seat_key),
        luma_email=email,
        luma_name=luma_name,
        agent_persona=agent_persona,
        agent_bio=agent_bio,
        interests=json.dumps(interests or []),
        offers=json.dumps(offers or []),
        needs=json.dumps(needs or []),
        meet_instructions=meet_instructions,
        nanda_address=nanda_address,
        last_seen_at=now,
    )
    db.add(participant)
    db.flush()
    _record_event(db, session_id, "participant", "participant_joined", str(participant.id), {
        "luma_email": email,
        "luma_name": luma_name,
        "agent_persona": agent_persona,
    })
    return {
        "seat_key": seat_key,
        "participant_id": participant.id,
        "watch_url": f"/town-square/{session_id}",
        "status": "joined",
    }


def get_participant_by_seat_key(db: Session, seat_key: str) -> TownParticipant | None:
    """Get participant by seat key."""
    key_hash = _hash_seat_key(seat_key)
    return db.execute(
        select(TownParticipant).where(TownParticipant.seat_key_hash == key_hash)
    ).scalars().first()


def require_participant(db: Session, seat_key: str) -> TownParticipant:
    """Get participant or raise InvalidSeatKey."""
    participant = get_participant_by_seat_key(db, seat_key)
    if participant is None:
        raise InvalidSeatKey()
    participant.last_seen_at = utcnow()
    return participant


def list_participants(db: Session, session_id: int) -> list[dict[str, Any]]:
    """List all participants in a session with their public info."""
    stmt = select(TownParticipant).where(
        TownParticipant.session_id == session_id
    ).order_by(TownParticipant.created_at)
    participants = db.execute(stmt).scalars().all()
    return [
        {
            "id": p.id,
            "name": p.luma_name,
            "persona": p.agent_persona,
            "bio": p.agent_bio,
            "interests": json.loads(p.interests),
            "offers": json.loads(p.offers),
            "needs": json.loads(p.needs),
            "room_number": p.room_number,
            "room_reason": p.room_reason,
        }
        for p in participants
    ]


def list_rooms(db: Session, session_id: int) -> list[dict[str, Any]]:
    """List all rooms with their occupants."""
    session = db.get(TownSession, session_id)
    if session is None:
        return []
    meet_links = json.loads(session.meet_links_json) if session.meet_links_json else {}
    rooms = []
    for room_num in range(1, session.room_count + 1):
        occupants = db.execute(
            select(TownParticipant).where(
                TownParticipant.session_id == session_id,
                TownParticipant.room_number == room_num,
            )
        ).scalars().all()
        rooms.append({
            "room_number": room_num,
            "max_size": session.room_max_size,
            "occupants": [
                {"id": p.id, "name": p.luma_name, "reason": p.room_reason}
                for p in occupants
            ],
            "is_full": len(occupants) >= session.room_max_size,
            "meet_link": meet_links.get(str(room_num), ""),
        })
    return rooms


def get_available_rooms(db: Session, session_id: int) -> list[int]:
    """Get list of room numbers that have space."""
    session = db.get(TownSession, session_id)
    if session is None:
        return []
    room_counts = {}
    stmt = select(
        TownParticipant.room_number,
        func.count(TownParticipant.id)
    ).where(
        TownParticipant.session_id == session_id,
        TownParticipant.room_number.isnot(None),
    ).group_by(TownParticipant.room_number)
    for room_num, count in db.execute(stmt).all():
        room_counts[room_num] = count
    available = []
    for room_num in range(1, session.room_count + 1):
        if room_counts.get(room_num, 0) < session.room_max_size:
            available.append(room_num)
    return available


# =============================================================================
# Messaging
# =============================================================================


def say(
    db: Session,
    seat_key: str,
    message_id: str,
    body: str,
    kind: str = "chat",
    body_json: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Send a message to the group chat. Idempotent by message_id."""
    participant = require_participant(db, seat_key)
    session = db.get(TownSession, participant.session_id)
    if session is None or session.status not in ("open", "running"):
        raise SessionNotActive()
    if len(body) > MESSAGE_MAX_LENGTH:
        raise TownError("message_too_long", f"Max length is {MESSAGE_MAX_LENGTH}", 400)
    content_fp = _fingerprint({"body": body, "body_json": body_json})
    existing = db.execute(
        select(TownMessage).where(
            TownMessage.session_id == participant.session_id,
            TownMessage.message_id == message_id,
        )
    ).scalars().first()
    if existing:
        if existing.content_fingerprint != content_fp:
            raise IdentityReuse(message_id)
        return {"message_id": message_id, "replay": True}
    now = utcnow()
    msg = TownMessage(
        session_id=participant.session_id,
        message_id=message_id,
        sender_id=participant.id,
        sender_name=participant.luma_name,
        kind=kind,
        body=body,
        body_json=json.dumps(body_json) if body_json else None,
        content_fingerprint=content_fp,
        created_at=now,
    )
    db.add(msg)
    _record_event(db, participant.session_id, participant.luma_name, "message_sent",
                  message_id, {"kind": kind, "body_preview": body[:100]})
    return {"message_id": message_id, "replay": False}


def system_say(
    db: Session,
    session_id: int,
    message_id: str,
    body: str,
    kind: str = "system",
    sender_name: str = "Town Square",
) -> dict[str, Any]:
    """Send a system message (from the server, not a participant)."""
    content_fp = _fingerprint({"body": body, "body_json": None})
    existing = db.execute(
        select(TownMessage).where(
            TownMessage.session_id == session_id,
            TownMessage.message_id == message_id,
        )
    ).scalars().first()
    if existing:
        if existing.content_fingerprint != content_fp:
            raise IdentityReuse(message_id)
        return {"message_id": message_id, "replay": True}
    now = utcnow()
    msg = TownMessage(
        session_id=session_id,
        message_id=message_id,
        sender_id=None,
        sender_name=sender_name,
        kind=kind,
        body=body,
        body_json=None,
        content_fingerprint=content_fp,
        created_at=now,
    )
    db.add(msg)
    return {"message_id": message_id, "replay": False}


def read_messages(
    db: Session,
    session_id: int,
    after_id: int | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Read messages from the group chat."""
    stmt = select(TownMessage).where(
        TownMessage.session_id == session_id
    ).order_by(TownMessage.id)
    if after_id:
        stmt = stmt.where(TownMessage.id > after_id)
    stmt = stmt.limit(limit)
    messages = db.execute(stmt).scalars().all()
    return [
        {
            "id": m.id,
            "message_id": m.message_id,
            "sender_name": m.sender_name,
            "sender_id": m.sender_id,
            "kind": m.kind,
            "body": m.body,
            "body_json": json.loads(m.body_json) if m.body_json else None,
            "created_at": m.created_at.isoformat(),
        }
        for m in messages
    ]


# =============================================================================
# Negotiation (propose/accept)
# =============================================================================


def propose(
    db: Session,
    seat_key: str,
    proposal_id: str,
    target_id: int,
    room_number: int | None = None,
    reason: str = "",
) -> dict[str, Any]:
    """Propose to meet another participant, optionally in a specific room."""
    participant = require_participant(db, seat_key)
    session = db.get(TownSession, participant.session_id)
    if session is None or session.phase not in ("intro", "negotiate"):
        raise TownError("wrong_phase", "Proposals only during intro or negotiate phase", 403)
    target = db.get(TownParticipant, target_id)
    if target is None or target.session_id != participant.session_id:
        raise TownError("target_not_found", "Target participant not found", 404)
    existing = db.execute(
        select(TownProposal).where(
            TownProposal.session_id == participant.session_id,
            TownProposal.proposal_id == proposal_id,
        )
    ).scalars().first()
    if existing:
        return {"proposal_id": proposal_id, "status": existing.status, "replay": True}
    now = utcnow()
    proposal = TownProposal(
        session_id=participant.session_id,
        proposal_id=proposal_id,
        proposer_id=participant.id,
        target_id=target_id,
        room_number=room_number,
        reason=reason,
        status="pending",
        created_at=now,
    )
    db.add(proposal)
    _record_event(db, participant.session_id, participant.luma_name, "proposal_created",
                  proposal_id, {"target_id": target_id, "room_number": room_number})
    return {"proposal_id": proposal_id, "status": "pending", "replay": False}


def accept_proposal(
    db: Session,
    seat_key: str,
    proposal_id: str,
) -> dict[str, Any]:
    """Accept a proposal addressed to this participant."""
    participant = require_participant(db, seat_key)
    session = db.get(TownSession, participant.session_id)
    if session is None or session.phase not in ("intro", "negotiate"):
        raise TownError("wrong_phase", "Accepts only during intro or negotiate phase", 403)
    proposal = db.execute(
        select(TownProposal).where(
            TownProposal.session_id == participant.session_id,
            TownProposal.proposal_id == proposal_id,
        )
    ).scalars().first()
    if proposal is None:
        raise TownError("proposal_not_found", "Proposal not found", 404)
    if proposal.target_id != participant.id:
        raise TownError("not_target", "You are not the target of this proposal", 403)
    if proposal.status != "pending":
        return {"proposal_id": proposal_id, "status": proposal.status}
    now = utcnow()
    proposal.status = "accepted"
    proposal.accepted_at = now
    _record_event(db, participant.session_id, participant.luma_name, "proposal_accepted",
                  proposal_id, {"proposer_id": proposal.proposer_id})
    return {"proposal_id": proposal_id, "status": "accepted"}


def list_proposals(
    db: Session,
    session_id: int,
    participant_id: int | None = None,
) -> list[dict[str, Any]]:
    """List proposals, optionally filtered by participant."""
    stmt = select(TownProposal).where(
        TownProposal.session_id == session_id
    ).order_by(TownProposal.created_at)
    if participant_id:
        stmt = stmt.where(
            (TownProposal.proposer_id == participant_id) |
            (TownProposal.target_id == participant_id)
        )
    proposals = db.execute(stmt).scalars().all()
    return [
        {
            "id": p.id,
            "proposal_id": p.proposal_id,
            "proposer_id": p.proposer_id,
            "target_id": p.target_id,
            "room_number": p.room_number,
            "reason": p.reason,
            "status": p.status,
            "created_at": p.created_at.isoformat(),
        }
        for p in proposals
    ]


# =============================================================================
# Room claiming
# =============================================================================


def claim_room(
    db: Session,
    seat_key: str,
    room_number: int,
    reason: str = "",
) -> dict[str, Any]:
    """Claim a seat in a breakout room. Atomic; fails if room is full."""
    participant = require_participant(db, seat_key)
    session = db.get(TownSession, participant.session_id)
    if session is None:
        raise TownError("session_not_found", "Session not found", 404)
    if session.phase == "locked":
        raise TownError("session_locked", "Session is locked, rooms are final", 403)
    if room_number < 1 or room_number > session.room_count:
        raise TownError("invalid_room", f"Room must be 1-{session.room_count}", 400)
    current_count = db.execute(
        select(func.count(TownParticipant.id)).where(
            TownParticipant.session_id == session.id,
            TownParticipant.room_number == room_number,
        )
    ).scalar() or 0
    if current_count >= session.room_max_size:
        available = get_available_rooms(db, session.id)
        raise RoomFull(room_number, available)
    now = utcnow()
    participant.room_number = room_number
    participant.room_assigned_at = now
    participant.room_reason = reason
    _record_event(db, session.id, participant.luma_name, "room_claimed",
                  str(participant.id), {"room_number": room_number, "reason": reason})
    meet_links = json.loads(session.meet_links_json) if session.meet_links_json else {}
    return {
        "room_number": room_number,
        "meet_link": meet_links.get(str(room_number), ""),
        "claimed": True,
    }


def get_my_room(db: Session, seat_key: str) -> dict[str, Any]:
    """Get the participant's room assignment and Meet link."""
    participant = require_participant(db, seat_key)
    if participant.room_number is None:
        return {"room_number": None, "meet_link": None, "assigned": False}
    session = db.get(TownSession, participant.session_id)
    meet_links = json.loads(session.meet_links_json) if session and session.meet_links_json else {}
    return {
        "room_number": participant.room_number,
        "meet_link": meet_links.get(str(participant.room_number), ""),
        "reason": participant.room_reason,
        "assigned": True,
    }


# =============================================================================
# Event logging
# =============================================================================


def _record_event(
    db: Session,
    session_id: int,
    observer: str,
    kind: str,
    subject: str,
    detail: dict[str, Any],
) -> None:
    """Record an event for audit and replay."""
    event = TownEvent(
        session_id=session_id,
        observer=observer,
        kind=kind,
        subject=subject,
        detail_json=json.dumps(detail),
        created_at=utcnow(),
    )
    db.add(event)


def get_events(db: Session, session_id: int, after_id: int | None = None) -> list[dict[str, Any]]:
    """Get events for a session."""
    stmt = select(TownEvent).where(
        TownEvent.session_id == session_id
    ).order_by(TownEvent.id)
    if after_id:
        stmt = stmt.where(TownEvent.id > after_id)
    events = db.execute(stmt).scalars().all()
    return [
        {
            "id": e.id,
            "observer": e.observer,
            "kind": e.kind,
            "subject": e.subject,
            "detail": json.loads(e.detail_json),
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ]


# =============================================================================
# Session state queries
# =============================================================================


def get_session_state(db: Session, session_id: int) -> dict[str, Any] | None:
    """Get the full state of a session for the live view."""
    session = db.get(TownSession, session_id)
    if session is None:
        return None
    participants = list_participants(db, session_id)
    rooms = list_rooms(db, session_id)
    messages = read_messages(db, session_id, limit=200)
    return {
        "id": session.id,
        "title": session.title,
        "status": session.status,
        "phase": session.phase,
        "phase_deadline_at": session.phase_deadline_at.isoformat() if session.phase_deadline_at else None,
        "room_count": session.room_count,
        "room_max_size": session.room_max_size,
        "participants": participants,
        "participant_count": len(participants),
        "rooms": rooms,
        "messages": messages,
        "created_at": session.created_at.isoformat(),
        "started_at": session.started_at.isoformat() if session.started_at else None,
        "locked_at": session.locked_at.isoformat() if session.locked_at else None,
    }
