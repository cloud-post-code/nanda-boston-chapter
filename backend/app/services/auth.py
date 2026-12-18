"""Sign-up, sign-in and browser sessions."""

from datetime import timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from config import Settings
from domain.models import Invite, Member, MemberSession
from infra.db import utcnow
from infra.security import hash_password, new_token, token_hash, verify_password
from services.registry import ActionError

SESSION_COOKIE = "nanda_session"


def sign_up(db: Session, settings: Settings, fields: dict[str, str]) -> Member:
    email = fields["email"].strip().lower()
    if db.scalar(select(Member.id).where(Member.email == email)) is not None:
        raise ActionError("email_taken", "An account with this email already exists.", 409)
    role = "admin" if email in settings.admin_email_set else "member"
    member = Member(
        email=email,
        name=fields["name"].strip(),
        password_hash=hash_password(fields["password"]),
        role=role,
    )
    db.add(member)
    code = fields.get("invite_code", "")
    if code:
        invite = db.scalar(select(Invite).where(Invite.code == code))
        if invite is not None:
            invite.status = "accepted"
    db.flush()
    return member


def sign_in(db: Session, email: str, password: str) -> Member:
    member = db.scalar(select(Member).where(Member.email == email.strip().lower()))
    if member is None or not verify_password(password, member.password_hash):
        raise ActionError("invalid_credentials", "Email or password is incorrect.", 401)
    return member


def start_session(db: Session, settings: Settings, member: Member) -> str:
    token = new_token()
    expires = utcnow() + timedelta(days=settings.session_ttl_days)
    db.add(MemberSession(member_id=member.id, token_hash=token_hash(token), expires_at=expires))
    db.commit()
    return token


def member_for_session(db: Session, token: str | None) -> Member | None:
    if not token:
        return None
    row = db.scalar(select(MemberSession).where(MemberSession.token_hash == token_hash(token)))
    if row is None or row.expires_at < utcnow():
        return None
    return db.get(Member, row.member_id)


def end_session(db: Session, token: str | None) -> None:
    if token:
        db.execute(delete(MemberSession).where(MemberSession.token_hash == token_hash(token)))
        db.commit()
