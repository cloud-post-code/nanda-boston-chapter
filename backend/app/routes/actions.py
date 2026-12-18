"""REST access to the action registry, for the dashboard and for agents over HTTP."""

from typing import Any

from fastapi import APIRouter, Body

from routes.deps import Caller
from services.registry import MEMBER_TEXT_NOTICE, actions_for, run_action

router = APIRouter(prefix="/api/actions", tags=["actions"])


@router.get("")
def list_actions(ctx: Caller) -> dict[str, Any]:
    return {"actions": [a.describe() for a in actions_for(ctx.member)]}


@router.post("/{name}")
def call_action(
    name: str, ctx: Caller, body: dict[str, Any] | None = Body(default=None)
) -> dict[str, Any]:
    result = run_action(name, ctx, body)
    if ctx.via_agent:
        return {**result, "_notice": MEMBER_TEXT_NOTICE}
    return result
