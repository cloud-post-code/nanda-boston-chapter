"""Application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response

from config import get_settings
from domain import models  # noqa: F401  (registers tables)
from infra.db import Base, get_engine
from routes import actions, agent_hub, auth, join, mcp, public, town_square
from services import (  # noqa: F401
    actions_community,
    actions_index,
    actions_people,
    actions_profile,
    actions_town,
    join_requests,
)
from services.registry import ActionError

API_PREFIXES = ("api/", "mcp", "health", "skill.md", "llms.txt")
NOT_FOUND = {"detail": {"code": "not_found", "message": "Not found."}}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    if get_settings().auto_create_schema:
        Base.metadata.create_all(get_engine())
    yield


def _find(roots: list[Path], path: str) -> Path | None:
    """The first file at `path` inside one of the served folders, never outside them."""
    for root in roots:
        target = (root / path).resolve()
        if target.is_file() and target.is_relative_to(root.resolve()):
            return target
    return None


def _mount_pages(app: FastAPI, site: Path | None, dist: Path | None) -> None:
    """One site: the landing page at `/`, the dashboard on every other page path."""
    roots = [root for root in (site, dist) if root is not None]

    def html(file: Path) -> Response:
        # Revalidate pages on every visit, so a deploy is never hidden by a cached copy.
        return FileResponse(file, headers={"Cache-Control": "no-cache"})

    @app.get("/{path:path}", include_in_schema=False)
    def page(path: str) -> Response:
        if path.startswith(API_PREFIXES):
            return JSONResponse(NOT_FOUND, 404)
        if not path and site is not None:
            return html(site / "index.html")
        found = _find(roots, path) if path else None
        if found is not None:
            return FileResponse(found)
        is_file_path = path.startswith("assets/") or "." in path.rsplit("/", 1)[-1]
        if dist is not None and not is_file_path:
            return html(dist / "index.html")  # client-side routing
        return JSONResponse(NOT_FOUND, 404)


def _served(folder: str) -> Path | None:
    path = Path(folder) if folder else None
    return path if path is not None and (path / "index.html").is_file() else None


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.chapter_name, version="1.0.0", lifespan=lifespan)

    @app.exception_handler(ActionError)
    async def action_error(_: Request, exc: ActionError) -> JSONResponse:
        return JSONResponse({"detail": exc.as_detail()}, status_code=exc.status)

    if settings.join_origin_list:
        # The static site posts its join form from another origin. No cookies cross over.
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.join_origin_list,
            allow_methods=["POST"],
            allow_headers=["content-type"],
        )
    for module in (public, auth, agent_hub, actions, mcp, join, town_square):
        app.include_router(module.router)
    site, dist = _served(settings.site_dir), _served(settings.frontend_dist)
    if site is not None or dist is not None:
        _mount_pages(app, site, dist)
    return app


app = create_app()
