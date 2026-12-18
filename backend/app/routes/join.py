"""The public join form: name and email, no account."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, EmailStr, StringConstraints

from routes.deps import Db, rate_limit_auth
from services import join_requests

router = APIRouter(prefix="/api", tags=["join"])

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class Join(BaseModel):
    name: Name
    email: EmailStr
    website: str = ""  # hidden from people; only bots fill it in


@router.post("/join", status_code=201, dependencies=[Depends(rate_limit_auth)])
def join(
    body: Join, response: Response, db: Db, origin: Annotated[str | None, Header()] = None
) -> dict[str, str]:
    """Always answers "joined", so the form never reveals whether an email was already known."""
    if not body.website and not join_requests.record(db, body.name, body.email, origin or ""):
        response.status_code = 200
    return {"status": "joined"}
