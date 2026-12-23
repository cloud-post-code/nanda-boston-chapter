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


class DemoSubmission(Base):
    """A submission from someone who wants to present a demo at a chapter event."""

    __tablename__ = "demo_submissions"

    id: Mapped[int] = _pk()
    member_id: Mapped[int | None] = mapped_column(
        ForeignKey("members.id", ondelete="SET NULL"), index=True, nullable=True
    )
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(320), index=True)
    organisation: Mapped[str] = _text(200)
    demo_title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    target_event: Mapped[str] = mapped_column(String(40))
    demo_url: Mapped[str] = _text(500)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = _created()
