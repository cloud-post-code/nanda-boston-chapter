"""Unauthenticated endpoints: health, chapter facts and agent instructions."""

from typing import Any

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from sqlalchemy import func, select, text

from domain.models import Member
from routes.deps import Config, Db
from services.skill import llms_txt, skill_markdown

router = APIRouter(tags=["public"])


@router.get("/health")
def health(db: Db, settings: Config) -> dict[str, Any]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "chapter": settings.chapter_id}


@router.get("/api/chapter")
def chapter(db: Db, settings: Config) -> dict[str, Any]:
    return {
        "id": settings.chapter_id,
        "name": settings.chapter_name,
        "site_url": settings.base_url,
        "chapter_node_url": settings.chapter_node_url or None,
        "members": db.scalar(select(func.count(Member.id))),
    }


@router.get("/skill.md", response_class=PlainTextResponse)
def skill(settings: Config) -> PlainTextResponse:
    return PlainTextResponse(skill_markdown(settings), media_type="text/markdown")


@router.get("/llms.txt", response_class=PlainTextResponse)
def llms(settings: Config) -> str:
    return llms_txt(settings)
