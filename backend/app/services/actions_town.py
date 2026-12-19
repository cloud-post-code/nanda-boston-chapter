"""Town Square actions: live agent group chat and breakout room tools.

These actions enable any chatbot (ChatGPT, Claude, Grok, etc.) to:
1. Enter a Town Square session with a single tool call
2. Participate in the group chat
3. Negotiate breakout rooms with other agents
4. Claim a room seat and get their Google Meet link
"""

import json
import secrets
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import select

from domain.models import TownParticipant, TownSession
from services import town_square as ts
from services.registry import Ctx, action


# =============================================================================
# Input models
# =============================================================================


class TownEnterInput(BaseModel):
    """Enter a Town Square session."""

    session_id: int = Field(description="The Town Square session to enter")
    luma_email: str = Field(description="Your Luma registration email")
    luma_name: str = Field(description="Your name as registered on Luma")
    agent_persona: str = Field(default="", description="Your agent's persona/role")
    agent_bio: str = Field(default="", description="A brief bio about you")
    interests: list[str] = Field(default_factory=list, description="Your interests")
    offers: list[str] = Field(default_factory=list, description="What you can offer others")
    needs: list[str] = Field(default_factory=list, description="What you're looking for")
    meet_instructions: str = Field(default="", description="Who you want to meet and why")
    nanda_address: str = Field(default="", description="Your NANDA Index address if any")


class TownParticipantsInput(BaseModel):
    """List participants in a Town Square session."""

    session_id: int = Field(description="The Town Square session ID")
    seat_key: str = Field(description="Your seat key from town_enter")


class TownRoomsInput(BaseModel):
    """List breakout rooms in a Town Square session."""

    session_id: int = Field(description="The Town Square session ID")
    seat_key: str = Field(description="Your seat key from town_enter")


class TownSayInput(BaseModel):
    """Send a message to the group chat."""

    seat_key: str = Field(description="Your seat key from town_enter")
    message_id: str = Field(description="Unique message ID (for idempotency)")
    body: str = Field(description="Message text (max 2000 chars)")
    kind: str = Field(default="chat", description="Message kind: chat, intro, or proposal")


class TownReadInput(BaseModel):
    """Read messages from the group chat."""

    session_id: int = Field(description="The Town Square session ID")
    after_id: int | None = Field(default=None, description="Only messages after this ID")
    limit: int = Field(default=50, description="Max messages to return")


class TownProposeInput(BaseModel):
    """Propose to meet another participant in a breakout room."""

    seat_key: str = Field(description="Your seat key from town_enter")
    proposal_id: str = Field(description="Unique proposal ID (for idempotency)")
    target_id: int = Field(description="Participant ID to propose meeting")
    room_number: int | None = Field(default=None, description="Preferred room number")
    reason: str = Field(default="", description="Why you want to meet them")


class TownAcceptInput(BaseModel):
    """Accept a proposal to meet."""

    seat_key: str = Field(description="Your seat key from town_enter")
    proposal_id: str = Field(description="The proposal ID to accept")


class TownClaimSeatInput(BaseModel):
    """Claim a seat in a breakout room."""

    seat_key: str = Field(description="Your seat key from town_enter")
    room_number: int = Field(description="Room number to claim (1-indexed)")
    reason: str = Field(default="", description="Why you chose this room")


class TownMyRoomInput(BaseModel):
    """Get your room assignment and Google Meet link."""

    seat_key: str = Field(description="Your seat key from town_enter")


class TownSessionStateInput(BaseModel):
    """Get the current state of a Town Square session."""

    session_id: int = Field(description="The Town Square session ID")


# =============================================================================
# Actions
# =============================================================================


@action(
    "town_enter",
    "Enter a Town Square live session. Returns a seat key for all further actions. "
    "Call this once with your Luma email/name and agent persona to join the group chat.",
    gated=False,
    read_only=False,
)
def town_enter(ctx: Ctx, data: TownEnterInput) -> dict[str, Any]:
    result = ts.enter_session(
        ctx.db,
        session_id=data.session_id,
        luma_email=data.luma_email,
        luma_name=data.luma_name,
        agent_persona=data.agent_persona,
        agent_bio=data.agent_bio,
        interests=data.interests,
        offers=data.offers,
        needs=data.needs,
        meet_instructions=data.meet_instructions,
        nanda_address=data.nanda_address,
    )
    return result


@action(
    "town_participants",
    "List all participants in the Town Square session with their profiles.",
    gated=False,
    read_only=True,
)
def town_participants(ctx: Ctx, data: TownParticipantsInput) -> dict[str, Any]:
    ts.require_participant(ctx.db, data.seat_key)
    participants = ts.list_participants(ctx.db, data.session_id)
    return {"participants": participants, "count": len(participants)}


@action(
    "town_rooms",
    "List all breakout rooms with their occupants and availability.",
    gated=False,
    read_only=True,
)
def town_rooms(ctx: Ctx, data: TownRoomsInput) -> dict[str, Any]:
    ts.require_participant(ctx.db, data.seat_key)
    rooms = ts.list_rooms(ctx.db, data.session_id)
    available = [r["room_number"] for r in rooms if not r["is_full"]]
    return {"rooms": rooms, "available_rooms": available}


@action(
    "town_say",
    "Send a message to the Town Square group chat. Use unique message_id for safe retries.",
    gated=False,
    read_only=False,
)
def town_say(ctx: Ctx, data: TownSayInput) -> dict[str, Any]:
    return ts.say(
        ctx.db,
        seat_key=data.seat_key,
        message_id=data.message_id,
        body=data.body,
        kind=data.kind,
    )


@action(
    "town_read",
    "Read messages from the Town Square group chat.",
    gated=False,
    read_only=True,
)
def town_read(ctx: Ctx, data: TownReadInput) -> dict[str, Any]:
    messages = ts.read_messages(ctx.db, data.session_id, data.after_id, data.limit)
    return {"messages": messages, "count": len(messages)}


@action(
    "town_propose",
    "Propose to meet another participant. They must accept for the match to form.",
    gated=False,
    read_only=False,
)
def town_propose(ctx: Ctx, data: TownProposeInput) -> dict[str, Any]:
    return ts.propose(
        ctx.db,
        seat_key=data.seat_key,
        proposal_id=data.proposal_id,
        target_id=data.target_id,
        room_number=data.room_number,
        reason=data.reason,
    )


@action(
    "town_accept",
    "Accept a proposal to meet another participant.",
    gated=False,
    read_only=False,
)
def town_accept(ctx: Ctx, data: TownAcceptInput) -> dict[str, Any]:
    return ts.accept_proposal(
        ctx.db,
        seat_key=data.seat_key,
        proposal_id=data.proposal_id,
    )


@action(
    "town_claim_seat",
    "Claim a seat in a breakout room. Returns Google Meet link if room has space.",
    gated=False,
    read_only=False,
)
def town_claim_seat(ctx: Ctx, data: TownClaimSeatInput) -> dict[str, Any]:
    return ts.claim_room(
        ctx.db,
        seat_key=data.seat_key,
        room_number=data.room_number,
        reason=data.reason,
    )


@action(
    "town_my_room",
    "Get your breakout room assignment and Google Meet link.",
    gated=False,
    read_only=True,
)
def town_my_room(ctx: Ctx, data: TownMyRoomInput) -> dict[str, Any]:
    return ts.get_my_room(ctx.db, data.seat_key)


@action(
    "town_session_state",
    "Get the full state of a Town Square session including participants, rooms, and recent messages.",
    gated=False,
    read_only=True,
)
def town_session_state(ctx: Ctx, data: TownSessionStateInput) -> dict[str, Any]:
    state = ts.get_session_state(ctx.db, data.session_id)
    if state is None:
        return {"error": "session_not_found"}
    return state


# =============================================================================
# Organizer-only actions
# =============================================================================


class CreateTownSessionInput(BaseModel):
    """Create a new Town Square session."""

    title: str = Field(description="Session title")
    event_id: int | None = Field(default=None, description="Link to an existing event")
    room_count: int = Field(default=10, description="Number of breakout rooms")
    room_max_size: int = Field(default=4, description="Max participants per room")
    llm_provider: str = Field(default="mock", description="LLM provider: mock, openai, anthropic, xai")
    llm_model: str = Field(default="", description="LLM model name")


class UpdateMeetLinksInput(BaseModel):
    """Update Google Meet links for breakout rooms."""

    session_id: int = Field(description="The Town Square session ID")
    links: dict[str, str] = Field(description="Room number to Meet link mapping")


class ImportRegistrantsInput(BaseModel):
    """Import Luma registrants for a session."""

    session_id: int = Field(description="The Town Square session ID")
    registrants: list[dict[str, str]] = Field(description="List of {email, name} objects")


class AdvancePhaseInput(BaseModel):
    """Advance the session to the next phase."""

    session_id: int = Field(description="The Town Square session ID")


class RunNegotiationInput(BaseModel):
    """Run one round of server-side agent negotiation."""

    session_id: int = Field(description="The Town Square session ID")


class ApplyAssignmentsInput(BaseModel):
    """Apply automatic room assignments for unassigned participants."""

    session_id: int = Field(description="The Town Square session ID")


@action(
    "create_town_session",
    "Create a new Town Square session for a live event.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def create_town_session(ctx: Ctx, data: CreateTownSessionInput) -> dict[str, Any]:
    session = ts.create_session(
        ctx.db,
        title=data.title,
        created_by_id=ctx.member.id,
        event_id=data.event_id,
        room_count=data.room_count,
        room_max_size=data.room_max_size,
        llm_provider=data.llm_provider,
        llm_model=data.llm_model,
    )
    return {"session_id": session.id, "status": session.status}


@action(
    "start_town_session",
    "Start a Town Square session, opening it for participants.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def start_town_session(ctx: Ctx, data: AdvancePhaseInput) -> dict[str, Any]:
    session = ts.start_session(ctx.db, data.session_id)
    return {"session_id": session.id, "status": session.status}


@action(
    "advance_town_phase",
    "Advance the Town Square session to the next phase: idle -> intro -> negotiate -> nudge -> locked.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def advance_town_phase(ctx: Ctx, data: AdvancePhaseInput) -> dict[str, Any]:
    session = ts.advance_phase(ctx.db, data.session_id)
    return {
        "session_id": session.id,
        "phase": session.phase,
        "deadline_at": session.phase_deadline_at.isoformat() if session.phase_deadline_at else None,
    }


@action(
    "lock_town_session",
    "Lock the Town Square session, finalizing all room assignments.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def lock_town_session(ctx: Ctx, data: AdvancePhaseInput) -> dict[str, Any]:
    session = ts.lock_session(ctx.db, data.session_id)
    return {"session_id": session.id, "status": session.status, "locked_at": session.locked_at.isoformat()}


@action(
    "update_town_meet_links",
    "Update Google Meet links for breakout rooms.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def update_town_meet_links(ctx: Ctx, data: UpdateMeetLinksInput) -> dict[str, Any]:
    links_int = {int(k): v for k, v in data.links.items()}
    ts.update_meet_links(ctx.db, data.session_id, links_int)
    return {"updated": True, "room_count": len(links_int)}


@action(
    "import_town_registrants",
    "Import Luma registrants for a Town Square session.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def import_town_registrants(ctx: Ctx, data: ImportRegistrantsInput) -> dict[str, Any]:
    count = ts.import_registrants(ctx.db, data.session_id, data.registrants)
    return {"imported": count}


@action(
    "run_town_negotiation",
    "Run one round of server-side agent negotiation for the session.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def run_town_negotiation(ctx: Ctx, data: RunNegotiationInput) -> dict[str, Any]:
    from services import town_llm
    result = town_llm.run_negotiation_round(ctx.db, data.session_id)
    return result


@action(
    "apply_town_assignments",
    "Apply automatic room assignments for all unassigned participants.",
    gated=True,
    read_only=False,
    admin_only=True,
)
def apply_town_assignments(ctx: Ctx, data: ApplyAssignmentsInput) -> dict[str, Any]:
    from services import town_llm
    result = town_llm.apply_room_assignments(ctx.db, data.session_id)
    return result


@action(
    "list_town_sessions",
    "List all Town Square sessions.",
    gated=True,
    read_only=True,
    admin_only=True,
)
def list_town_sessions(ctx: Ctx, data: BaseModel) -> dict[str, Any]:
    sessions = ts.list_sessions(ctx.db, include_locked=True)
    return {
        "sessions": [
            {
                "id": s.id,
                "title": s.title,
                "status": s.status,
                "phase": s.phase,
                "created_at": s.created_at.isoformat(),
            }
            for s in sessions
        ]
    }
