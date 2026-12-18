"""Turn database rows into the JSON shapes the API returns."""

from datetime import datetime
from typing import Any

from domain.models import AgentConnection, Event, Member, Startup


def iso(value: datetime | None) -> str | None:
    return value.isoformat().replace("+00:00", "Z") if value else None


def member_public(m: Member) -> dict[str, Any]:
    return {
        "id": m.id,
        "name": m.name,
        "headline": m.headline,
        "organisation": m.organisation,
        "location": m.location,
        "bio": m.bio,
        "linkedin_url": m.linkedin_url,
        "website_url": m.website_url,
        "interests": m.interests,
        "offers": m.offers,
        "needs": m.needs,
        "joined_at": iso(m.created_at),
    }


def member_private(m: Member) -> dict[str, Any]:
    return {
        **member_public(m),
        "email": m.email,
        "role": m.role,
        "profile_completed_at": iso(m.profile_completed_at),
    }


def member_brief(m: Member) -> dict[str, Any]:
    return {"id": m.id, "name": m.name, "headline": m.headline, "organisation": m.organisation}


def connection_view(c: AgentConnection) -> dict[str, Any]:
    return {
        "id": c.id,
        "label": c.label,
        "platform": c.platform,
        "agent_name": c.agent_name,
        "nanda_address": c.nanda_address,
        "nanda_verified_at": iso(c.nanda_verified_at),
        "chapter_agent_id": c.chapter_agent_id,
        "status": c.status,
        "token_hint": c.token_hint,
        "created_at": iso(c.created_at),
        "connected_at": iso(c.connected_at),
        "last_seen_at": iso(c.last_seen_at),
    }


def startup_view(s: Startup, owner: Member | None) -> dict[str, Any]:
    return {
        "id": s.id,
        "name": s.name,
        "tagline": s.tagline,
        "description": s.description,
        "stage": s.stage,
        "technologies": s.technologies,
        "funding_status": s.funding_status,
        "seeking_investment": s.seeking_investment,
        "website_url": s.website_url,
        "owner": member_brief(owner) if owner else None,
        "created_at": iso(s.created_at),
    }


def event_view(e: Event, counts: dict[str, int], my_rsvp: str | None) -> dict[str, Any]:
    return {
        "id": e.id,
        "title": e.title,
        "description": e.description,
        "starts_at": iso(e.starts_at),
        "ends_at": iso(e.ends_at),
        "location": e.location,
        "url": e.url,
        "creator_id": e.creator_id,
        "rsvp_counts": counts,
        "my_rsvp": my_rsvp,
    }
