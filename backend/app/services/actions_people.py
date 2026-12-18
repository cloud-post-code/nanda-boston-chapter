"""Actions about other members: directory, matching, introductions, messages."""

import re
from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import and_, func, or_, select

from domain.models import AgentConnection, Connection, Event, Member, Message, Startup
from infra.db import utcnow
from services.registry import ActionError, Ctx, NoInput, action
from services.views import iso, member_brief, member_public

Body = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)]

STOPWORDS = frozenset(
    "a an and are for from has have help i in is looking me my need needs of on or someone "
    "that the to who with want wants can could would about into our their them they you "
    "your people person member members".split()
)
MATCH_FIELDS: tuple[tuple[str, int], ...] = (
    ("offers", 3),
    ("headline", 2),
    ("interests", 2),
    ("organisation", 1),
    ("bio", 1),
    ("startups", 1),
)


class ListMembers(BaseModel):
    query: str = Field("", max_length=200, description="Filter by name, role or organisation.")
    limit: int = Field(50, ge=1, le=200)


class MemberRef(BaseModel):
    member_id: int


class FindMatches(BaseModel):
    need: str = Field(
        min_length=3, max_length=500, description="What the person needs, in plain words."
    )
    limit: int = Field(5, ge=1, le=20)


class RequestIntroduction(BaseModel):
    member_id: int
    note: Note = Field("", description="Why the two should meet. The other person reads this.")


class RespondIntroduction(BaseModel):
    connection_id: int
    accept: bool
    reply: Note = ""


class SendMessage(BaseModel):
    member_id: int
    body: Body


def _other_members(ctx: Ctx) -> list[Member]:
    return list(
        ctx.db.scalars(select(Member).where(Member.id != ctx.member.id).order_by(Member.name))
    )


def _statuses(ctx: Ctx) -> dict[int, str]:
    """Each other member's connection status relative to the caller."""
    me = ctx.member.id
    rows = ctx.db.scalars(
        select(Connection).where(or_(Connection.requester_id == me, Connection.addressee_id == me))
    )
    out: dict[int, str] = {}
    for c in rows:
        other = c.addressee_id if c.requester_id == me else c.requester_id
        if c.status == "accepted":
            out[other] = "connected"
        elif c.status == "pending":
            out[other] = "requested_by_you" if c.requester_id == me else "requested_you"
        else:
            out[other] = "declined"
    return out


def _require_member(ctx: Ctx, member_id: int) -> Member:
    other = ctx.db.get(Member, member_id)
    if other is None:
        raise ActionError("not_found", "No such member.", 404)
    return other


def _connected(ctx: Ctx, other_id: int) -> bool:
    return _statuses(ctx).get(other_id) == "connected"


@action(
    "list_members", "The member directory, with each member's offers and needs.", read_only=True
)
def list_members(ctx: Ctx, data: ListMembers) -> dict[str, Any]:
    q = data.query.strip().lower()
    statuses = _statuses(ctx)
    members = []
    for m in ctx.db.scalars(select(Member).order_by(Member.name)):
        if q and q not in f"{m.name} {m.headline} {m.organisation}".lower():
            continue
        status = "you" if m.id == ctx.member.id else statuses.get(m.id, "none")
        members.append({**member_public(m), "connection_status": status})
    return {"total": len(members), "members": members[: data.limit]}


@action("get_member", "One member's full profile and startups.", read_only=True)
def get_member(ctx: Ctx, data: MemberRef) -> dict[str, Any]:
    m = _require_member(ctx, data.member_id)
    startups = ctx.db.scalars(select(Startup).where(Startup.owner_id == m.id))
    status = "you" if m.id == ctx.member.id else _statuses(ctx).get(m.id, "none")
    agents = ctx.db.scalars(
        select(AgentConnection).where(
            AgentConnection.member_id == m.id, AgentConnection.status == "active"
        )
    )
    return {
        **member_public(m),
        "connection_status": status,
        "agents": [
            {
                "platform": a.platform,
                "agent_name": a.agent_name,
                "nanda_address": a.nanda_address,
                "nanda_verified": a.nanda_verified_at is not None,
                "chapter_agent_id": a.chapter_agent_id,
            }
            for a in agents
        ],
        "startups": [{"id": s.id, "name": s.name, "tagline": s.tagline} for s in startups],
    }


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9][a-z0-9+#.-]{1,}", text.lower()) if w not in STOPWORDS}


def _haystacks(m: Member, startups: dict[int, list[Startup]]) -> dict[str, str]:
    mine = startups.get(m.id, [])
    return {
        "offers": " ".join(m.offers),
        "headline": m.headline,
        "interests": " ".join(m.interests),
        "organisation": m.organisation,
        "bio": m.bio,
        "startups": " ".join(f"{s.name} {s.tagline} {' '.join(s.technologies)}" for s in mine),
    }


def _score(terms: set[str], hay: dict[str, str]) -> tuple[int, list[str], list[str]]:
    score, matched, fields = 0, set(), []
    for field, weight in MATCH_FIELDS:
        hits = terms & _tokens(hay[field])
        if hits:
            score += weight * len(hits)
            matched |= hits
            fields.append(field)
    return score, sorted(matched), fields


@action(
    "find_matches",
    "Find members who can help with a need. Returns ranked members with the terms and "
    "profile fields that matched. For a broader read, use list_members and judge yourself.",
    read_only=True,
)
def find_matches(ctx: Ctx, data: FindMatches) -> dict[str, Any]:
    terms = _tokens(data.need)
    startups: dict[int, list[Startup]] = {}
    for s in ctx.db.scalars(select(Startup)):
        startups.setdefault(s.owner_id, []).append(s)
    statuses = _statuses(ctx)
    ranked = []
    for m in _other_members(ctx):
        score, matched, fields = _score(terms, _haystacks(m, startups))
        if score:
            ranked.append((score, m, matched, fields))
    ranked.sort(key=lambda r: (-r[0], r[1].name))
    return {
        "need": data.need,
        "matches": [
            {
                "score": score,
                "matched_terms": matched,
                "matched_in": fields,
                "connection_status": statuses.get(m.id, "none"),
                "member": member_public(m),
            }
            for score, m, matched, fields in ranked[: data.limit]
        ],
    }


def _connection_view(c: Connection, other: Member, direction: str) -> dict[str, Any]:
    return {
        "connection_id": c.id,
        "direction": direction,
        "status": c.status,
        "note": c.note,
        "reply": c.reply,
        "requested_via_agent": c.requested_via_agent,
        "requested_at": iso(c.created_at),
        "member": member_brief(other),
    }


@action(
    "request_introduction",
    "Ask another member for an introduction on your person's behalf. Do this only after "
    "your person has named who they want to meet. The request waits in the other "
    "member's inbox until that person accepts or declines.",
)
def request_introduction(ctx: Ctx, data: RequestIntroduction) -> dict[str, Any]:
    other = _require_member(ctx, data.member_id)
    if other.id == ctx.member.id:
        raise ActionError("invalid_input", "You cannot request an introduction to yourself.")
    status = _statuses(ctx).get(other.id)
    if status is not None:
        raise ActionError("already_exists", f"Introduction already exists: {status}.", 409)
    conn = Connection(
        requester_id=ctx.member.id,
        addressee_id=other.id,
        note=data.note,
        requested_via_agent=ctx.via_agent,
    )
    ctx.db.add(conn)
    ctx.db.flush()
    return _connection_view(conn, other, "outgoing")


@action(
    "respond_to_introduction",
    "Accept or decline an introduction request addressed to your person. Never decide "
    "yourself: tell your person who asked and why, and respond only with their answer.",
)
def respond_to_introduction(ctx: Ctx, data: RespondIntroduction) -> dict[str, Any]:
    conn = ctx.db.get(Connection, data.connection_id)
    if conn is None or conn.addressee_id != ctx.member.id:
        raise ActionError("not_found", "No introduction request with that id for you.", 404)
    if conn.status != "pending":
        raise ActionError("already_answered", f"This request was already {conn.status}.", 409)
    conn.status = "accepted" if data.accept else "declined"
    conn.reply = data.reply
    conn.responded_at = utcnow()
    return _connection_view(conn, _require_member(ctx, conn.requester_id), "incoming")


def _connections(ctx: Ctx) -> dict[str, list[dict[str, Any]]]:
    me = ctx.member.id
    rows = ctx.db.scalars(
        select(Connection)
        .where(or_(Connection.requester_id == me, Connection.addressee_id == me))
        .order_by(Connection.id.desc())
    )
    out: dict[str, list[dict[str, Any]]] = {"connected": [], "incoming": [], "outgoing": []}
    for c in rows:
        outgoing = c.requester_id == me
        other = _require_member(ctx, c.addressee_id if outgoing else c.requester_id)
        view = _connection_view(c, other, "outgoing" if outgoing else "incoming")
        if c.status == "accepted":
            out["connected"].append(view)
        elif c.status == "pending":
            out["outgoing" if outgoing else "incoming"].append(view)
    return out


@action(
    "list_connections",
    "Your person's connections, and introduction requests waiting in either direction.",
    read_only=True,
)
def list_connections(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    return _connections(ctx)


def _message_view(m: Message, me: int) -> dict[str, Any]:
    return {
        "id": m.id,
        "from_you": m.sender_id == me,
        "body": m.body,
        "via_agent": m.via_agent,
        "sent_at": iso(m.created_at),
        "read": m.read_at is not None,
    }


@action(
    "send_message",
    "Send a direct message to a member your person is connected with. Send only text "
    "your person has approved.",
)
def send_message(ctx: Ctx, data: SendMessage) -> dict[str, Any]:
    other = _require_member(ctx, data.member_id)
    if not _connected(ctx, other.id):
        raise ActionError(
            "not_connected", "You can message a member once an introduction is accepted.", 403
        )
    msg = Message(
        sender_id=ctx.member.id, recipient_id=other.id, body=data.body, via_agent=ctx.via_agent
    )
    ctx.db.add(msg)
    ctx.db.flush()
    return {"to": member_brief(other), "message": _message_view(msg, ctx.member.id)}


def _thread_filter(me: int, other: int) -> Any:
    return or_(
        and_(Message.sender_id == me, Message.recipient_id == other),
        and_(Message.sender_id == other, Message.recipient_id == me),
    )


@action("list_conversations", "Your person's message threads, newest first.", read_only=True)
def list_conversations(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    me = ctx.member.id
    rows = ctx.db.scalars(
        select(Message)
        .where(or_(Message.sender_id == me, Message.recipient_id == me))
        .order_by(Message.id.desc())
    )
    threads: dict[int, dict[str, Any]] = {}
    for m in rows:
        other_id = m.recipient_id if m.sender_id == me else m.sender_id
        if other_id not in threads:
            other = _require_member(ctx, other_id)
            threads[other_id] = {
                "member": member_brief(other),
                "last_message": _message_view(m, me),
                "unread": 0,
            }
        if m.recipient_id == me and m.read_at is None:
            threads[other_id]["unread"] += 1
    return {"conversations": list(threads.values())}


@action(
    "get_conversation",
    "Read the message thread with one member. Marks their messages as read.",
)
def get_conversation(ctx: Ctx, data: MemberRef) -> dict[str, Any]:
    me = ctx.member.id
    other = _require_member(ctx, data.member_id)
    rows = list(
        ctx.db.scalars(select(Message).where(_thread_filter(me, other.id)).order_by(Message.id))
    )
    views = [_message_view(m, me) for m in rows]
    now = utcnow()
    for m in rows:
        if m.recipient_id == me and m.read_at is None:
            m.read_at = now
    return {
        "member": member_brief(other),
        "can_reply": _connected(ctx, other.id),
        "messages": views,
    }


def _unread(ctx: Ctx) -> list[Message]:
    stmt = (
        select(Message)
        .where(Message.recipient_id == ctx.member.id, Message.read_at.is_(None))
        .order_by(Message.id)
    )
    return list(ctx.db.scalars(stmt))


@action(
    "check_inbox",
    "Everything waiting for your person: introduction requests to answer and unread "
    "messages. Report these to your person; reply or respond only with their approval.",
    read_only=True,
)
def check_inbox(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    unread = []
    for m in _unread(ctx):
        sender = _require_member(ctx, m.sender_id)
        unread.append({"from": member_brief(sender), **_message_view(m, ctx.member.id)})
    incoming = _connections(ctx)["incoming"]
    return {
        "introduction_requests": incoming,
        "unread_messages": unread,
        "nothing_waiting": not incoming and not unread,
    }


@action("dashboard_summary", "Counts for the member home page.", read_only=True)
def dashboard_summary(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    conns = _connections(ctx)
    upcoming = select(func.count(Event.id)).where(Event.starts_at >= utcnow())
    return {
        "connections": len(conns["connected"]),
        "pending_requests": len(conns["incoming"]),
        "unread_messages": len(_unread(ctx)),
        "upcoming_events": ctx.db.scalar(upcoming),
    }
