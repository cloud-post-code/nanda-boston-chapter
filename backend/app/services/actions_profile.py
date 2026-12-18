"""Actions about the member's own profile, agent identity and the chapter."""

from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import func, select

from domain.membership_form import FIELDS, INSTRUCTIONS
from domain.models import Event, Member, Startup
from infra.db import utcnow
from services.registry import ActionError, Ctx, NoInput, action, has_active_agent
from services.views import connection_view, member_private

Short = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]
Url = Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Tags = Annotated[list[Tag], Field(max_length=25)]

PROFILE_KEYS = (
    "name",
    "headline",
    "organisation",
    "location",
    "bio",
    "interests",
    "offers",
    "needs",
    "linkedin_url",
    "website_url",
)
AGENT_KEYS = {
    "agent_platform": "platform",
    "agent_name": "agent_name",
    "nanda_address": "nanda_address",
    "chapter_agent_id": "chapter_agent_id",
}


class ProfilePatch(BaseModel):
    name: (
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
        | None
    ) = None
    headline: Short | None = None
    organisation: Short | None = None
    location: Short | None = None
    bio: Long | None = None
    interests: Tags | None = None
    offers: Tags | None = None
    needs: Tags | None = None
    linkedin_url: Url | None = None
    website_url: Url | None = None


class AgentIdentity(BaseModel):
    agent_platform: Short | None = Field(None, description="Your product name, e.g. Claude.")
    agent_name: Short | None = None
    nanda_address: Short | None = Field(None, description="Address in the NANDA Index.")
    chapter_agent_id: Short | None = Field(None, description="Agent id on the chapter node.")


class MembershipForm(ProfilePatch, AgentIdentity):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    headline: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    offers: Annotated[list[Tag], Field(min_length=1, max_length=25)]
    needs: Annotated[list[Tag], Field(min_length=1, max_length=25)]
    confirmed_by_person: bool = Field(
        description="True only after the person has seen the filled form and approved it."
    )


def _apply_profile(member: Member, data: BaseModel) -> None:
    for key in PROFILE_KEYS:
        value = getattr(data, key, None)
        if value is not None:
            setattr(member, key, value)


def _apply_agent(ctx: Ctx, data: BaseModel) -> None:
    if ctx.connection is None:
        return
    for key, column in AGENT_KEYS.items():
        value = getattr(data, key, None)
        if value is None:
            continue
        if column == "nanda_address" and value != ctx.connection.nanda_address:
            ctx.connection.nanda_verified_at = None
        setattr(ctx.connection, column, value)


def _me(ctx: Ctx) -> dict[str, Any]:
    return {
        "member": member_private(ctx.member),
        "agent_ready": ctx.via_agent or has_active_agent(ctx.db, ctx.member.id),
        "this_connection": connection_view(ctx.connection) if ctx.connection else None,
    }


@action(
    "whoami", "Who you are acting for: their profile and agent status.", gated=False, read_only=True
)
def whoami(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    return _me(ctx)


@action(
    "get_chapter_info",
    "About the chapter: name, links and how many members, startups and events it has.",
    gated=False,
    read_only=True,
)
def get_chapter_info(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    s = ctx.settings
    upcoming = select(func.count(Event.id)).where(Event.starts_at >= utcnow())
    return {
        "id": s.chapter_id,
        "name": s.chapter_name,
        "site_url": s.base_url,
        "dashboard_url": f"{s.base_url}/hub",
        "chapter_node_url": s.chapter_node_url or None,
        "nanda_index_skill_url": s.nanda_index_skill_url,
        "members": ctx.db.scalar(select(func.count(Member.id))),
        "startups": ctx.db.scalar(select(func.count(Startup.id))),
        "upcoming_events": ctx.db.scalar(upcoming),
    }


@action(
    "get_membership_form",
    "Get the membership form to fill in for your person, with what is already on file. "
    "Call this first when setting up or reviewing a membership.",
    read_only=True,
)
def get_membership_form(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    conn = ctx.connection
    fields = []
    for spec in FIELDS:
        key = spec["key"]
        if key in AGENT_KEYS:
            current = getattr(conn, AGENT_KEYS[key]) if conn else ""
        else:
            current = getattr(ctx.member, key)
        fields.append({**spec, "current_value": current})
    return {
        "instructions": INSTRUCTIONS,
        "fields": fields,
        "submit_with": "submit_membership_form",
        "completed": ctx.member.profile_completed_at is not None,
    }


@action(
    "submit_membership_form",
    "Submit the membership form after the person has confirmed it. Saves their profile "
    "and your agent identity to the chapter.",
)
def submit_membership_form(ctx: Ctx, data: MembershipForm) -> dict[str, Any]:
    if not data.confirmed_by_person:
        raise ActionError(
            "confirmation_required",
            "Show the person the filled form and submit only after they confirm it.",
        )
    _apply_profile(ctx.member, data)
    _apply_agent(ctx, data)
    ctx.member.profile_completed_at = utcnow()
    return {"saved": True, **_me(ctx)}


@action("update_profile", "Change parts of the person's chapter profile. Send only what changes.")
def update_profile(ctx: Ctx, data: ProfilePatch) -> dict[str, Any]:
    _apply_profile(ctx.member, data)
    return _me(ctx)


@action(
    "update_agent_identity",
    "Record your own identity: platform, name, NANDA Index address, chapter agent id.",
)
def update_agent_identity(ctx: Ctx, data: AgentIdentity) -> dict[str, Any]:
    if ctx.connection is None:
        raise ActionError("agent_only", "Only a connected agent can set its own identity.")
    _apply_agent(ctx, data)
    return _me(ctx)
