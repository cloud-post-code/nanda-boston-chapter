"""Database schema."""

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from infra.db import Base, UTCDateTime, utcnow


def _pk() -> Mapped[int]:
    return mapped_column(Integer, primary_key=True)


def _fk(target: str) -> Mapped[int]:
    return mapped_column(ForeignKey(target, ondelete="CASCADE"), index=True)


def _text(length: int = 200) -> Mapped[str]:
    return mapped_column(String(length), default="")


def _list() -> Mapped[list[Any]]:
    return mapped_column(JSON, default=list)


def _created() -> Mapped[datetime]:
    return mapped_column(UTCDateTime, default=utcnow)


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = _pk()
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(20), default="member")
    headline: Mapped[str] = _text()
    organisation: Mapped[str] = _text()
    location: Mapped[str] = _text()
    bio: Mapped[str] = mapped_column(Text, default="")
    linkedin_url: Mapped[str] = _text(300)
    website_url: Mapped[str] = _text(300)
    interests: Mapped[list[Any]] = _list()
    offers: Mapped[list[Any]] = _list()
    needs: Mapped[list[Any]] = _list()
    profile_completed_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class MemberSession(Base):
    __tablename__ = "member_sessions"

    id: Mapped[int] = _pk()
    member_id: Mapped[int] = _fk("members.id")
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime)
    created_at: Mapped[datetime] = _created()


class AgentConnection(Base):
    __tablename__ = "agent_connections"

    id: Mapped[int] = _pk()
    member_id: Mapped[int] = _fk("members.id")
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    token_hint: Mapped[str] = mapped_column(String(12))
    label: Mapped[str] = _text(80)
    platform: Mapped[str] = _text(60)
    agent_name: Mapped[str] = _text(120)
    nanda_address: Mapped[str] = _text(320)
    nanda_verified_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    chapter_agent_id: Mapped[str] = _text(120)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    connected_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    last_seen_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class Startup(Base):
    __tablename__ = "startups"

    id: Mapped[int] = _pk()
    owner_id: Mapped[int] = _fk("members.id")
    name: Mapped[str] = mapped_column(String(120))
    tagline: Mapped[str] = _text()
    description: Mapped[str] = mapped_column(Text, default="")
    stage: Mapped[str] = _text(40)
    technologies: Mapped[list[Any]] = _list()
    funding_status: Mapped[str] = _text(40)
    seeking_investment: Mapped[bool] = mapped_column(Boolean, default=False)
    website_url: Mapped[str] = _text(300)
    created_at: Mapped[datetime] = _created()


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = _pk()
    creator_id: Mapped[int] = _fk("members.id")
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text, default="")
    starts_at: Mapped[datetime] = mapped_column(UTCDateTime, index=True)
    ends_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    location: Mapped[str] = _text()
    url: Mapped[str] = _text(300)
    created_at: Mapped[datetime] = _created()


class EventRsvp(Base):
    __tablename__ = "event_rsvps"
    __table_args__ = (UniqueConstraint("event_id", "member_id"),)

    id: Mapped[int] = _pk()
    event_id: Mapped[int] = _fk("events.id")
    member_id: Mapped[int] = _fk("members.id")
    status: Mapped[str] = mapped_column(String(20))


class Group(Base):
    __tablename__ = "community_groups"

    id: Mapped[int] = _pk()
    creator_id: Mapped[int] = _fk("members.id")
    name: Mapped[str] = mapped_column(String(120), unique=True)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = _created()


class GroupMembership(Base):
    __tablename__ = "group_memberships"
    __table_args__ = (UniqueConstraint("group_id", "member_id"),)

    id: Mapped[int] = _pk()
    group_id: Mapped[int] = _fk("community_groups.id")
    member_id: Mapped[int] = _fk("members.id")


class Connection(Base):
    """An introduction between two members: requested, then accepted or declined."""

    __tablename__ = "member_connections"
    __table_args__ = (UniqueConstraint("requester_id", "addressee_id"),)

    id: Mapped[int] = _pk()
    requester_id: Mapped[int] = _fk("members.id")
    addressee_id: Mapped[int] = _fk("members.id")
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    note: Mapped[str] = mapped_column(Text, default="")
    reply: Mapped[str] = mapped_column(Text, default="")
    requested_via_agent: Mapped[bool] = mapped_column(Boolean, default=False)
    responded_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = _pk()
    sender_id: Mapped[int] = _fk("members.id")
    recipient_id: Mapped[int] = _fk("members.id")
    body: Mapped[str] = mapped_column(Text)
    via_agent: Mapped[bool] = mapped_column(Boolean, default=False)
    read_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class Poll(Base):
    __tablename__ = "polls"

    id: Mapped[int] = _pk()
    creator_id: Mapped[int] = _fk("members.id")
    question: Mapped[str] = mapped_column(String(300))
    options: Mapped[list[Any]] = _list()
    closes_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class PollVote(Base):
    __tablename__ = "poll_votes"
    __table_args__ = (UniqueConstraint("poll_id", "member_id"),)

    id: Mapped[int] = _pk()
    poll_id: Mapped[int] = _fk("polls.id")
    member_id: Mapped[int] = _fk("members.id")
    option_index: Mapped[int] = mapped_column(Integer)


class Invite(Base):
    __tablename__ = "invites"

    id: Mapped[int] = _pk()
    inviter_id: Mapped[int] = _fk("members.id")
    email: Mapped[str] = mapped_column(String(320), index=True)
    name: Mapped[str] = _text(120)
    message: Mapped[str] = mapped_column(Text, default="")
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(20), default="sent")
    created_at: Mapped[datetime] = _created()


class JoinRequest(Base):
    """Someone who left their name and email on the public site. Not a member account."""

    __tablename__ = "join_requests"

    id: Mapped[int] = _pk()
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    source: Mapped[str] = _text(300)
    created_at: Mapped[datetime] = _created()


# =============================================================================
# Town Square - Live agent group chat and breakout room engine
# =============================================================================


class TownSession(Base):
    """A live Town Square event session where agents negotiate breakout rooms."""

    __tablename__ = "town_sessions"

    id: Mapped[int] = _pk()
    event_id: Mapped[int | None] = mapped_column(
        ForeignKey("events.id", ondelete="SET NULL"), index=True, default=None
    )
    title: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(20), default="setup", index=True)
    phase: Mapped[str] = mapped_column(String(30), default="idle")
    room_count: Mapped[int] = mapped_column(Integer, default=10)
    room_max_size: Mapped[int] = mapped_column(Integer, default=4)
    meet_links_json: Mapped[str] = mapped_column(Text, default="{}")
    phase_started_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    phase_deadline_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    intro_duration_secs: Mapped[int] = mapped_column(Integer, default=120)
    negotiate_duration_secs: Mapped[int] = mapped_column(Integer, default=300)
    nudge_duration_secs: Mapped[int] = mapped_column(Integer, default=60)
    llm_provider: Mapped[str] = mapped_column(String(20), default="mock")
    llm_model: Mapped[str] = mapped_column(String(100), default="")
    created_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("members.id", ondelete="SET NULL"), default=None
    )
    created_at: Mapped[datetime] = _created()
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    locked_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)


class TownParticipant(Base):
    """An agent seated in a Town Square session, with its persona and room assignment."""

    __tablename__ = "town_participants"

    id: Mapped[int] = _pk()
    session_id: Mapped[int] = _fk("town_sessions.id")
    seat_key: Mapped[str] = mapped_column(String(64))
    seat_key_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    luma_email: Mapped[str] = mapped_column(String(320), index=True)
    luma_name: Mapped[str] = mapped_column(String(200))
    agent_persona: Mapped[str] = _text()
    agent_bio: Mapped[str] = mapped_column(Text, default="")
    interests: Mapped[str] = mapped_column(Text, default="[]")
    offers: Mapped[str] = mapped_column(Text, default="[]")
    needs: Mapped[str] = mapped_column(Text, default="[]")
    meet_instructions: Mapped[str] = mapped_column(Text, default="")
    nanda_address: Mapped[str] = _text(320)
    room_number: Mapped[int | None] = mapped_column(Integer, default=None)
    room_assigned_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    room_reason: Mapped[str] = mapped_column(Text, default="")
    is_server_driven: Mapped[bool] = mapped_column(Boolean, default=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class TownMessage(Base):
    """A message in the shared Town Square group chat."""

    __tablename__ = "town_messages"
    __table_args__ = (UniqueConstraint("session_id", "message_id"),)

    id: Mapped[int] = _pk()
    session_id: Mapped[int] = _fk("town_sessions.id")
    message_id: Mapped[str] = mapped_column(String(64))
    sender_id: Mapped[int | None] = mapped_column(
        ForeignKey("town_participants.id", ondelete="SET NULL"), default=None
    )
    sender_name: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(30), default="chat")
    body: Mapped[str] = mapped_column(Text)
    body_json: Mapped[str | None] = mapped_column(Text, default=None)
    content_fingerprint: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = _created()


class TownProposal(Base):
    """A proposal for agents to meet in a breakout room."""

    __tablename__ = "town_proposals"
    __table_args__ = (UniqueConstraint("session_id", "proposal_id"),)

    id: Mapped[int] = _pk()
    session_id: Mapped[int] = _fk("town_sessions.id")
    proposal_id: Mapped[str] = mapped_column(String(64))
    proposer_id: Mapped[int] = _fk("town_participants.id")
    target_id: Mapped[int] = _fk("town_participants.id")
    room_number: Mapped[int | None] = mapped_column(Integer, default=None)
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    accepted_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    created_at: Mapped[datetime] = _created()


class TownEvent(Base):
    """An event log entry for Town Square audit and replay."""

    __tablename__ = "town_events"

    id: Mapped[int] = _pk()
    session_id: Mapped[int] = _fk("town_sessions.id")
    observer: Mapped[str] = mapped_column(String(100))
    kind: Mapped[str] = mapped_column(String(50))
    subject: Mapped[str] = mapped_column(String(200))
    detail_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = _created()


class TownRegistrant(Base):
    """A Luma registrant imported by organizers for a Town Square session."""

    __tablename__ = "town_registrants"
    __table_args__ = (UniqueConstraint("session_id", "email"),)

    id: Mapped[int] = _pk()
    session_id: Mapped[int] = _fk("town_sessions.id")
    email: Mapped[str] = mapped_column(String(320))
    name: Mapped[str] = mapped_column(String(200))
    imported_at: Mapped[datetime] = _created()
