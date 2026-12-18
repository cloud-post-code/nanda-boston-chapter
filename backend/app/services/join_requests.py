"""People who joined from the public site: recording them, and the organiser's list."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from domain.models import JoinRequest
from services.registry import ActionError, Ctx, NoInput, action
from services.views import iso


def record(db: Session, name: str, email: str, source: str) -> bool:
    """Store a join request. Returns False when this email had already joined."""
    address = email.strip().lower()
    if db.scalar(select(JoinRequest.id).where(JoinRequest.email == address)) is not None:
        return False
    db.add(JoinRequest(email=address, name=name, source=source[:300]))
    db.commit()
    return True


@action(
    "list_join_requests",
    "Organisers only: people who left their name and email on the public site, newest first.",
    read_only=True,
)
def list_join_requests(ctx: Ctx, _: NoInput) -> dict[str, Any]:
    if ctx.member.role != "admin":
        raise ActionError("admin_only", "Only chapter organisers can see join requests.", 403)
    rows = ctx.db.scalars(select(JoinRequest).order_by(JoinRequest.id.desc()))
    requests = [
        {"name": r.name, "email": r.email, "source": r.source, "joined_at": iso(r.created_at)}
        for r in rows
    ]
    return {"count": len(requests), "requests": requests}
