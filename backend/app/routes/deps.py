"""Request dependencies: settings, database, and who is calling."""

import time
from collections import defaultdict, deque
from typing import Annotated

from fastapi import Cookie, Depends, Header, Request
from sqlalchemy.orm import Session

from config import Settings, get_settings
from domain.models import Member
from infra.db import get_db
from services.agents import authenticate_agent
from services.auth import SESSION_COOKIE, member_for_session
from services.registry import ActionError, Ctx

Db = Annotated[Session, Depends(get_db)]
Config = Annotated[Settings, Depends(get_settings)]

_hits: dict[str, deque[float]] = defaultdict(deque)


def rate_limit_auth(request: Request, settings: Config) -> None:
    """Sliding one-minute window per client address on sign-up and sign-in."""
    key = request.client.host if request.client else "unknown"
    now = time.monotonic()
    window = _hits[key]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= settings.rate_auth_per_min:
        raise ActionError("rate_limited", "Too many attempts. Try again in a minute.", 429)
    window.append(now)


def current_member(
    db: Db, session: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None
) -> Member:
    member = member_for_session(db, session)
    if member is None:
        raise ActionError("not_signed_in", "Sign in first.", 401)
    return member


def bearer_token(authorization: str | None) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return None


def agent_ctx(db: Session, settings: Settings, token: str | None) -> Ctx:
    found = authenticate_agent(db, token) if token else None
    if found is None:
        raise ActionError("invalid_token", "Unknown or revoked connection token.", 401)
    member, connection = found
    return Ctx(db=db, member=member, settings=settings, connection=connection)


def caller(
    db: Db,
    settings: Config,
    authorization: Annotated[str | None, Header()] = None,
    session: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> Ctx:
    """An agent (Bearer connection token) or a signed-in person (session cookie)."""
    token = bearer_token(authorization)
    if token is not None:
        return agent_ctx(db, settings, token)
    return Ctx(db=db, member=current_member(db, session), settings=settings)


Caller = Annotated[Ctx, Depends(caller)]
SignedIn = Annotated[Member, Depends(current_member)]
