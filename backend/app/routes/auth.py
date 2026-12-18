"""Sign-up, sign-in, sign-out and the current member."""

from typing import Annotated, Any

from fastapi import APIRouter, Cookie, Depends, Response
from pydantic import BaseModel, EmailStr, Field

from config import Settings
from domain.models import Member
from routes.deps import Config, Db, SignedIn, rate_limit_auth
from services import auth
from services.registry import has_active_agent
from services.views import member_private

router = APIRouter(prefix="/api/auth", tags=["auth"])


class SignUp(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)
    name: str = Field(min_length=1, max_length=120)
    invite_code: str = Field("", max_length=64)


class SignIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=200)


def _me(db: Db, member: Member) -> dict[str, Any]:
    return {"member": member_private(member), "agent_ready": has_active_agent(db, member.id)}


def _set_cookie(response: Response, settings: Settings, token: str) -> None:
    response.set_cookie(
        auth.SESSION_COOKIE,
        token,
        max_age=settings.session_ttl_days * 86400,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/",
    )


@router.post("/sign-up", status_code=201, dependencies=[Depends(rate_limit_auth)])
def sign_up(body: SignUp, response: Response, db: Db, settings: Config) -> dict[str, Any]:
    member = auth.sign_up(db, settings, body.model_dump())
    _set_cookie(response, settings, auth.start_session(db, settings, member))
    return _me(db, member)


@router.post("/sign-in", dependencies=[Depends(rate_limit_auth)])
def sign_in(body: SignIn, response: Response, db: Db, settings: Config) -> dict[str, Any]:
    member = auth.sign_in(db, body.email, body.password)
    _set_cookie(response, settings, auth.start_session(db, settings, member))
    return _me(db, member)


@router.post("/sign-out", status_code=204)
def sign_out(
    response: Response,
    db: Db,
    session: Annotated[str | None, Cookie(alias=auth.SESSION_COOKIE)] = None,
) -> None:
    auth.end_session(db, session)
    response.delete_cookie(auth.SESSION_COOKIE, path="/")


@router.get("/me")
def me(member: SignedIn, db: Db) -> dict[str, Any]:
    return _me(db, member)
