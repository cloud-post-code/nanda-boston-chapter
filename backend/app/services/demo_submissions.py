"""Demo submissions: people wanting to present demos at chapter events."""

from typing import Any

from pydantic import BaseModel, EmailStr, field_validator
from sqlalchemy import select

from domain.models import DemoSubmission
from services.registry import Ctx, action
from services.views import iso

TARGET_EVENTS = ["jan_7th", "later_event"]
TARGET_LABELS = {"jan_7th": "Jan 7th", "later_event": "Later event"}


class SubmitDemoInput(BaseModel):
    name: str
    email: EmailStr
    organisation: str = ""
    demo_title: str
    description: str
    target_event: str
    demo_url: str = ""
    notes: str = ""

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name is required")
        return v.strip()[:120]

    @field_validator("demo_title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Demo title is required")
        return v.strip()[:200]

    @field_validator("description")
    @classmethod
    def description_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Description is required")
        return v.strip()

    @field_validator("target_event")
    @classmethod
    def valid_target(cls, v: str) -> str:
        if v not in TARGET_EVENTS:
            raise ValueError(f"target_event must be one of: {', '.join(TARGET_EVENTS)}")
        return v


class ListDemoSubmissionsInput(BaseModel):
    target_event: str | None = None

    @field_validator("target_event")
    @classmethod
    def valid_target(cls, v: str | None) -> str | None:
        if v is not None and v not in TARGET_EVENTS:
            raise ValueError(f"target_event must be one of: {', '.join(TARGET_EVENTS)}")
        return v


def _submission_view(s: DemoSubmission) -> dict[str, Any]:
    return {
        "id": s.id,
        "name": s.name,
        "email": s.email,
        "organisation": s.organisation,
        "demo_title": s.demo_title,
        "description": s.description,
        "target_event": s.target_event,
        "target_event_label": TARGET_LABELS.get(s.target_event, s.target_event),
        "demo_url": s.demo_url,
        "notes": s.notes,
        "submitted_at": iso(s.created_at),
    }


@action(
    "submit_demo",
    "Submit a demo to present at a chapter event.",
    gated=True,
    read_only=False,
)
def submit_demo(ctx: Ctx, data: SubmitDemoInput) -> dict[str, Any]:
    submission = DemoSubmission(
        member_id=ctx.member.id,
        name=data.name,
        email=str(data.email).lower(),
        organisation=data.organisation.strip()[:200],
        demo_title=data.demo_title,
        description=data.description,
        target_event=data.target_event,
        demo_url=data.demo_url.strip()[:500],
        notes=data.notes.strip(),
    )
    ctx.db.add(submission)
    ctx.db.flush()
    return {"submission": _submission_view(submission)}


@action(
    "list_demo_submissions",
    "Organisers only: view all demo submissions, optionally filtered by target event.",
    read_only=True,
    admin_only=True,
)
def list_demo_submissions(ctx: Ctx, data: ListDemoSubmissionsInput) -> dict[str, Any]:
    stmt = select(DemoSubmission).order_by(DemoSubmission.id.desc())
    if data.target_event:
        stmt = stmt.where(DemoSubmission.target_event == data.target_event)
    rows = ctx.db.scalars(stmt)
    submissions = [_submission_view(r) for r in rows]
    return {
        "count": len(submissions),
        "submissions": submissions,
        "target_events": [{"id": k, "label": v} for k, v in TARGET_LABELS.items()],
    }
