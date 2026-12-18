"""The Agent Hub: issue, list and revoke a member's agent connections."""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from routes.deps import Config, Db, SignedIn
from services import agents
from services.views import connection_view

router = APIRouter(prefix="/api", tags=["agent-hub"])


class NewConnection(BaseModel):
    label: str = Field("My agent", max_length=80)
    platform: str = Field("", max_length=60)


@router.get("/agent-hub")
def agent_hub(member: SignedIn, db: Db, settings: Config) -> dict[str, Any]:
    return agents.hub(db, settings, member)


@router.post("/agent-connections", status_code=201)
def create_connection(
    body: NewConnection, member: SignedIn, db: Db, settings: Config
) -> dict[str, Any]:
    connection, token = agents.create_connection(db, member, body.label, body.platform)
    return {
        "connection": connection_view(connection),
        "token": token,
        **agents.setup_material(settings, token),
    }


@router.delete("/agent-connections/{connection_id}", status_code=204)
def revoke_connection(connection_id: int, member: SignedIn, db: Db) -> None:
    agents.revoke_connection(db, member, connection_id)
