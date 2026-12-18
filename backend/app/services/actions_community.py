"""Actions about shared chapter spaces: startups, events, groups, polls, invites."""

from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, BaseModel, EmailStr, Field, StringConstraints
from sqlalchemy import func, select

from domain.models import (
    Event,
    EventRsvp,
    Group,
    GroupMembership,
    Invite,
    Member,
    Poll,
    PollVote,
    Startup,
)
from infra.db import utcnow
from infra.security import new_token
from services.registry import ActionError, Ctx, NoInput, action
from services.views import event_view, iso, member_brief, startup_view

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Short = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]
Url = Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Stage = Literal["idea", "pre-seed", "seed", "series-a", "growth", ""]
Funding = Literal["bootstrapped", "angel", "venture", "grant", ""]


class StartupFields(BaseModel):
    tagline: Short = ""
    description: Long = ""
    stage: Stage = ""
    technologies: list[Tag] = Field(default_factory=list, max_length=20)
    funding_status: Funding = ""
    seeking_investment: bool = False
    website_url: Url = ""


class RegisterStartup(StartupFields):
    name: Name


class UpdateStartup(BaseModel):
    startup_id: int
    name: Name | None = None
    tagline: Short | None = None
    description: Long | None = None
    stage: Stage | None = None
    technologies: list[Tag] | None = Field(None, max_length=20)
    funding_status: Funding | None = None
    seeking_investment: bool | None = None
    website_url: Url | None = None


class ListStartups(BaseModel):
    stage: str = ""
    technology: str = ""
    funding_status: str = ""
    seeking_investment: bool | None = None


class CreateEvent(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    starts_at: AwareDatetime = Field(description="ISO 8601 with a time zone offset.")
    ends_at: AwareDatetime | None = None
    description: Long = ""
    location: Short = ""
    url: Url = ""


class ListEvents(BaseModel):
    include_past: bool = False


class RsvpEvent(BaseModel):
    event_id: int
    status: Literal["going", "maybe", "not_going"]


class CreateGroup(BaseModel):
    name: Name
    description: Long = ""


class GroupRef(BaseModel):
    group_id: int


class CreatePoll(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=300)]
    options: list[Tag] = Field(min_length=2, max_length=8)
    closes_at: AwareDatetime | None = None


class VotePoll(BaseModel):
    poll_id: int
    option_index: int = Field(ge=0, description="Zero-based position of the chosen option.")


class SendInvite(BaseModel):
    email: EmailStr
    name: Short = ""
    message: Long = ""


def _owners(ctx: Ctx, ids: set[int]) -> dict[int, Member]:
    if not ids:
        return {}
    return {m.id: m for m in ctx.db.scalars(select(Member).where(Member.id.in_(ids)))}


@action("list_startups", "The chapter's startup directory, with optional filters.", read_only=True)
def list_startups(ctx: Ctx, data: ListStartups) -> dict[str, Any]:
    rows = list(ctx.db.scalars(select(Startup).order_by(Startup.name)))
    tech = data.technology.strip().lower()
    kept = [
        s
        for s in rows
        if (not data.stage or s.stage == data.stage)
        and (not data.funding_status or s.funding_status == data.funding_status)
        and (data.seeking_investment is None or s.seeking_investment == data.seeking_investment)
        and (not tech or any(tech in t.lower() for t in s.technologies))
    ]
    owners = _owners(ctx, {s.owner_id for s in kept})
    return {
        "total": len(kept),
        "startups": [startup_view(s, owners.get(s.owner_id)) for s in kept],
    }


@action("register_startup", "Add your person's startup to the chapter directory.")
def register_startup(ctx: Ctx, data: RegisterStartup) -> dict[str, Any]:
    startup = Startup(owner_id=ctx.member.id, **data.model_dump())
    ctx.db.add(startup)
    ctx.db.flush()
    return startup_view(startup, ctx.member)


@action("update_startup", "Change a startup your person registered. Send only what changes.")
def update_startup(ctx: Ctx, data: UpdateStartup) -> dict[str, Any]:
    startup = ctx.db.get(Startup, data.startup_id)
    if startup is None:
        raise ActionError("not_found", "No such startup.", 404)
    if startup.owner_id != ctx.member.id:
        raise ActionError("forbidden", "Only the member who registered it can change it.", 403)
    for key, value in data.model_dump(exclude={"startup_id"}, exclude_none=True).items():
        setattr(startup, key, value)
    return startup_view(startup, ctx.member)


def _event_views(ctx: Ctx, events: list[Event]) -> list[dict[str, Any]]:
    ids = [e.id for e in events]
    counts: dict[int, dict[str, int]] = {i: {} for i in ids}
    mine: dict[int, str] = {}
    if ids:
        for r in ctx.db.scalars(select(EventRsvp).where(EventRsvp.event_id.in_(ids))):
            counts[r.event_id][r.status] = counts[r.event_id].get(r.status, 0) + 1
            if r.member_id == ctx.member.id:
                mine[r.event_id] = r.status
    return [event_view(e, counts[e.id], mine.get(e.id)) for e in events]


@action("list_events", "Chapter events, soonest first. Upcoming only unless asked.", read_only=True)
def list_events(ctx: Ctx, data: ListEvents) -> dict[str, Any]:
    stmt = select(Event).order_by(Event.starts_at)
    if not data.include_past:
        stmt = stmt.where(Event.starts_at >= utcnow())
    events = list(ctx.db.scalars(stmt))
    return {"total": len(events), "events": _event_views(ctx, events)}


@action("create_event", "Organisers only: create a chapter event.", admin_only=True)
def create_event(ctx: Ctx, data: CreateEvent) -> dict[str, Any]:
    if data.ends_at is not None and data.ends_at < data.starts_at:
        raise ActionError("invalid_input", "ends_at is before starts_at.", 422)
    event = Event(creator_id=ctx.member.id, **data.model_dump())
    ctx.db.add(event)
    ctx.db.flush()
    return _event_views(ctx, [event])[0]


@action("rsvp_event", "Set your person's RSVP for an event: going, maybe or not_going.")
def rsvp_event(ctx: Ctx, data: RsvpEvent) -> dict[str, Any]:
    event = ctx.db.get(Event, data.event_id)
    if event is None:
        raise ActionError("not_found", "No such event.", 404)
    rsvp = ctx.db.scalar(
        select(EventRsvp).where(
            EventRsvp.event_id == event.id, EventRsvp.member_id == ctx.member.id
        )
    )
    if rsvp is None:
        ctx.db.add(EventRsvp(event_id=event.id, member_id=ctx.member.id, status=data.status))
    else:
        rsvp.status = data.status
    ctx.db.flush()
    return _event_views(ctx, [event])[0]


def _group_views(ctx: Ctx, groups: list[Group]) -> list[dict[str, Any]]:
    sizes: dict[int, int] = {}
    joined: set[int] = set()
    for gm in ctx.db.scalars(select(GroupMembership)):
        sizes[gm.group_id] = sizes.get(gm.group_id, 0) + 1
        if gm.member_id == ctx.member.id:
            joined.add(gm.group_id)
    return [
        {
            "id": g.id,
            "name": g.name,
            "description": g.description,
            "members": sizes.get(g.id, 0),
            "joined": g.id in joined,
            "creator_id": g.creator_id,
        }
        for g in groups
    ]


def _group(ctx: Ctx, group_id: int) -> Group:
    group = ctx.db.get(Group, group_id)
    if group is None:
        raise ActionError("not_found", "No such group.", 404)
    return group


def _membership(ctx: Ctx, group_id: int) -> GroupMembership | None:
    return ctx.db.scalar(
        select(GroupMembership).where(
            GroupMembership.group_id == group_id, GroupMembership.member_id == ctx.member.id
        )
    )


@action("list_groups", "Interest groups in the chapter.", read_only=True)
def list_groups(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    groups = list(ctx.db.scalars(select(Group).order_by(Group.name)))
    return {"total": len(groups), "groups": _group_views(ctx, groups)}


@action("create_group", "Create an interest group. Your person joins it automatically.")
def create_group(ctx: Ctx, data: CreateGroup) -> dict[str, Any]:
    taken = select(Group.id).where(func.lower(Group.name) == data.name.lower())
    if ctx.db.scalar(taken) is not None:
        raise ActionError("already_exists", "A group with this name already exists.", 409)
    group = Group(creator_id=ctx.member.id, name=data.name, description=data.description)
    ctx.db.add(group)
    ctx.db.flush()
    ctx.db.add(GroupMembership(group_id=group.id, member_id=ctx.member.id))
    ctx.db.flush()
    return _group_views(ctx, [group])[0]


@action("join_group", "Join an interest group.")
def join_group(ctx: Ctx, data: GroupRef) -> dict[str, Any]:
    group = _group(ctx, data.group_id)
    if _membership(ctx, group.id) is None:
        ctx.db.add(GroupMembership(group_id=group.id, member_id=ctx.member.id))
        ctx.db.flush()
    return _group_views(ctx, [group])[0]


@action("leave_group", "Leave an interest group.")
def leave_group(ctx: Ctx, data: GroupRef) -> dict[str, Any]:
    group = _group(ctx, data.group_id)
    membership = _membership(ctx, group.id)
    if membership is not None:
        ctx.db.delete(membership)
        ctx.db.flush()
    return _group_views(ctx, [group])[0]


def _poll_views(ctx: Ctx, polls: list[Poll]) -> list[dict[str, Any]]:
    ids = [p.id for p in polls]
    tallies: dict[int, dict[int, int]] = {i: {} for i in ids}
    mine: dict[int, int] = {}
    if ids:
        for v in ctx.db.scalars(select(PollVote).where(PollVote.poll_id.in_(ids))):
            tallies[v.poll_id][v.option_index] = tallies[v.poll_id].get(v.option_index, 0) + 1
            if v.member_id == ctx.member.id:
                mine[v.poll_id] = v.option_index
    now = utcnow()
    return [
        {
            "id": p.id,
            "question": p.question,
            "options": [
                {"index": i, "text": text, "votes": tallies[p.id].get(i, 0)}
                for i, text in enumerate(p.options)
            ],
            "total_votes": sum(tallies[p.id].values()),
            "my_vote": mine.get(p.id),
            "closes_at": iso(p.closes_at),
            "closed": p.closes_at is not None and p.closes_at < now,
            "creator_id": p.creator_id,
        }
        for p in polls
    ]


@action("list_polls", "Community polls with current results.", read_only=True)
def list_polls(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    polls = list(ctx.db.scalars(select(Poll).order_by(Poll.id.desc())))
    return {"total": len(polls), "polls": _poll_views(ctx, polls)}


@action("create_poll", "Ask the chapter a question with two to eight options.")
def create_poll(ctx: Ctx, data: CreatePoll) -> dict[str, Any]:
    poll = Poll(
        creator_id=ctx.member.id,
        question=data.question,
        options=data.options,
        closes_at=data.closes_at,
    )
    ctx.db.add(poll)
    ctx.db.flush()
    return _poll_views(ctx, [poll])[0]


@action("vote_poll", "Cast or change your person's vote in a poll. Vote as they tell you.")
def vote_poll(ctx: Ctx, data: VotePoll) -> dict[str, Any]:
    poll = ctx.db.get(Poll, data.poll_id)
    if poll is None:
        raise ActionError("not_found", "No such poll.", 404)
    if poll.closes_at is not None and poll.closes_at < utcnow():
        raise ActionError("closed", "This poll has closed.", 409)
    if data.option_index >= len(poll.options):
        raise ActionError("invalid_input", "No option at that position.", 422)
    vote = ctx.db.scalar(
        select(PollVote).where(PollVote.poll_id == poll.id, PollVote.member_id == ctx.member.id)
    )
    if vote is None:
        ctx.db.add(
            PollVote(poll_id=poll.id, member_id=ctx.member.id, option_index=data.option_index)
        )
    else:
        vote.option_index = data.option_index
    ctx.db.flush()
    return _poll_views(ctx, [poll])[0]


def _invite_view(ctx: Ctx, invite: Invite) -> dict[str, Any]:
    return {
        "id": invite.id,
        "email": invite.email,
        "name": invite.name,
        "message": invite.message,
        "status": invite.status,
        "join_url": f"{ctx.settings.base_url}/sign-up?invite={invite.code}",
        "sent_at": iso(invite.created_at),
    }


@action(
    "send_invite",
    "Invite someone to the chapter. Returns a personal join link; the chapter does not "
    "send email, so give the link to your person to share.",
)
def send_invite(ctx: Ctx, data: SendInvite) -> dict[str, Any]:
    email = data.email.lower()
    if ctx.db.scalar(select(Member.id).where(Member.email == email)) is not None:
        raise ActionError("already_member", "This person is already a member.", 409)
    invite = Invite(
        inviter_id=ctx.member.id,
        email=email,
        name=data.name,
        message=data.message,
        code=new_token(),
    )
    ctx.db.add(invite)
    ctx.db.flush()
    return {**_invite_view(ctx, invite), "inviter": member_brief(ctx.member)}


@action(
    "list_invites",
    "Invitations your person has sent and whether each was accepted.",
    read_only=True,
)
def list_invites(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    rows = list(
        ctx.db.scalars(
            select(Invite).where(Invite.inviter_id == ctx.member.id).order_by(Invite.id.desc())
        )
    )
    accepted = sum(1 for i in rows if i.status == "accepted")
    return {
        "sent": len(rows),
        "accepted": accepted,
        "pending": len(rows) - accepted,
        "invites": [_invite_view(ctx, i) for i in rows],
    }
