"""Agent connections: how a member's agent is tied to their account."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from config import Settings
from domain.models import AgentConnection, Member
from infra.db import utcnow
from infra.security import new_token, token_hash
from services.registry import ActionError, has_active_agent
from services.views import connection_view

TOKEN_PREFIX = "nbc_"

PROMPTS: list[dict[str, str]] = [
    {
        "id": "onboard",
        "title": "Set up my membership",
        "description": "Your agent fills in the membership form from what it knows about you.",
        "prompt": (
            "Using the {chapter} connection, get my membership form, fill in every field "
            "you can from what you already know about me, show me the filled form, ask me "
            "only for what is missing, and submit it once I confirm."
        ),
    },
    {
        "id": "find_people",
        "title": "Find people I should meet",
        "description": "Ranked matches for what you need, with the reason for each.",
        "prompt": (
            "Using the {chapter} connection, look at my profile and what I need, find the "
            "members who could help most, and tell me who they are and why. Do not contact "
            "anyone until I say so."
        ),
    },
    {
        "id": "inbox",
        "title": "Check my chapter inbox",
        "description": "Introduction requests, unread messages and upcoming events.",
        "prompt": (
            "Using the {chapter} connection, check my inbox. Tell me who wants an "
            "introduction and why, summarise unread messages, and suggest replies. "
            "Send nothing until I approve it."
        ),
    },
    {
        "id": "events",
        "title": "What's on, and RSVP",
        "description": "Upcoming chapter events.",
        "prompt": (
            "Using the {chapter} connection, list upcoming chapter events, tell me which "
            "fit my interests, and RSVP to the ones I pick."
        ),
    },
    {
        "id": "startup",
        "title": "Register my startup",
        "description": "Add your company to the chapter's startup directory.",
        "prompt": (
            "Using the {chapter} connection, register my startup in the chapter directory. "
            "Draft the entry from what you know, show it to me, and submit once I confirm."
        ),
    },
    {
        "id": "profile",
        "title": "Update my profile",
        "description": "Keep what you offer and what you need current.",
        "prompt": (
            "Using the {chapter} connection, compare my chapter profile with what you know "
            "about my current work, propose updates, and apply the ones I approve."
        ),
    },
    {
        "id": "submit_demo",
        "title": "Submit a demo",
        "description": "Propose a demo of what you're building for the open agentic web.",
        "prompt": (
            "Using the {chapter} connection, help me submit a demo for a chapter event. "
            "Ask about my project and what I want to present, fill in the submission form, "
            "and submit once I confirm the details."
        ),
    },
]


def create_connection(db: Session, member: Member, label: str, platform: str) -> tuple[Any, str]:
    token = new_token(TOKEN_PREFIX)
    conn = AgentConnection(
        member_id=member.id,
        token_hash=token_hash(token),
        token_hint=token[:8],
        label=label.strip()[:80] or "My agent",
        platform=platform.strip()[:60],
    )
    db.add(conn)
    db.commit()
    return conn, token


def list_connections(db: Session, member: Member) -> list[AgentConnection]:
    stmt = (
        select(AgentConnection)
        .where(AgentConnection.member_id == member.id, AgentConnection.status != "revoked")
        .order_by(AgentConnection.id)
    )
    return list(db.scalars(stmt))


def revoke_connection(db: Session, member: Member, connection_id: int) -> None:
    conn = db.get(AgentConnection, connection_id)
    if conn is None or conn.member_id != member.id:
        raise ActionError("not_found", "No such connection.", 404)
    conn.status = "revoked"
    db.commit()


def authenticate_agent(db: Session, token: str) -> tuple[Member, AgentConnection] | None:
    """Resolve a connection token. The first successful use activates the connection."""
    if not token.startswith(TOKEN_PREFIX):
        return None
    conn = db.scalar(select(AgentConnection).where(AgentConnection.token_hash == token_hash(token)))
    if conn is None or conn.status == "revoked":
        return None
    member = db.get(Member, conn.member_id)
    if member is None:
        return None
    now = utcnow()
    if conn.status == "pending":
        conn.status = "active"
        conn.connected_at = now
    conn.last_seen_at = now
    db.commit()
    return member, conn


def setup_material(settings: Settings, token: str) -> dict[str, str]:
    base = settings.base_url
    return {
        "mcp_url": f"{base}/mcp/{token}",
        "skill_url": f"{base}/skill.md",
        "connector_prompt": PROMPTS[0]["prompt"].format(chapter=settings.chapter_name),
        "paste_prompt": (
            f"Read {base}/skill.md and connect me to the {settings.chapter_name} chapter. "
            f"My connection token is {token} (keep it secret). Then get my membership form, "
            "fill in every field you can from what you already know about me, show me the "
            "filled form, ask me only for what is missing, and submit it once I confirm."
        ),
    }


def _providers(settings: Settings) -> list[dict[str, Any]]:
    def custom(url: str) -> str | None:
        return f"{url.rstrip('/')}/?q={{prompt}}" if url else None

    return [
        {
            "id": "claude",
            "name": "Claude",
            "launch_url": "https://claude.ai/new?q={prompt}",
            "connect": "connector",
            "steps": [
                "In Claude, open Settings, then Connectors, and choose Add custom connector.",
                "Paste your connector link and save.",
                "Start a chat and send the set-up prompt.",
            ],
        },
        {
            "id": "chatgpt",
            "name": "ChatGPT",
            "launch_url": "https://chatgpt.com/?q={prompt}",
            "connect": "connector",
            "steps": [
                "In ChatGPT, open Settings, then Connectors, and create a connector.",
                "Paste your connector link, choose no authentication, and save.",
                "Start a chat with the connector enabled and send the set-up prompt.",
            ],
        },
        {
            "id": "muse",
            "name": "Muse",
            "launch_url": custom(settings.muse_url),
            "connect": "prompt",
            "steps": ["Paste the set-up prompt into Muse. It includes everything Muse needs."],
        },
        {
            "id": "instinct",
            "name": "Instinct",
            "launch_url": custom(settings.instinct_url),
            "connect": "prompt",
            "steps": ["Paste the set-up prompt into Instinct. It includes everything it needs."],
        },
        {
            "id": "other",
            "name": "Another agent",
            "launch_url": None,
            "connect": "prompt",
            "steps": ["Paste the set-up prompt into your agent."],
        },
    ]


def hub(db: Session, settings: Settings, member: Member) -> dict[str, Any]:
    prompts = [{**p, "prompt": p["prompt"].format(chapter=settings.chapter_name)} for p in PROMPTS]
    return {
        "agent_ready": has_active_agent(db, member.id),
        "connections": [connection_view(c) for c in list_connections(db, member)],
        "providers": _providers(settings),
        "prompts": prompts,
        "skill_url": f"{settings.base_url}/skill.md",
        "nanda_index_skill_url": settings.nanda_index_skill_url,
    }
