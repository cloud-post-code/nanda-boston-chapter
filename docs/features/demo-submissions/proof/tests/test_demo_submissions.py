"""Proof tests for demo submissions."""

from collections.abc import Callable
from typing import Any

import httpx
import pytest


@pytest.fixture
def demo_input() -> dict[str, str]:
    return {
        "name": "Demo Person",
        "email": "demo@example.com",
        "organisation": "Demo Corp",
        "demo_title": "My AI Agent Demo",
        "description": "Building an AI agent that helps with scheduling meetings.",
        "target_event": "jan_7th",
        "demo_url": "https://github.com/example/demo",
        "notes": "Need a projector",
    }


def test_member_can_submit_demo(
    signup: Callable[..., httpx.Client],
    connect: Callable[[httpx.Client], dict[str, Any]],
    demo_input: dict[str, str],
) -> None:
    """Members can submit demos to present at chapter events."""
    client = signup("Test Member")
    creds = connect(client)
    bearer = {"authorization": f"Bearer {creds['token']}"}

    resp = client.post("/api/actions/submit_demo", json=demo_input, headers=bearer)
    assert resp.status_code == 200, resp.text

    data = resp.json()
    submission = data["submission"]
    assert submission["name"] == demo_input["name"]
    assert submission["email"] == demo_input["email"].lower()
    assert submission["demo_title"] == demo_input["demo_title"]
    assert submission["description"] == demo_input["description"]
    assert submission["target_event"] == demo_input["target_event"]
    assert submission["target_event_label"] == "Jan 7th"
    assert submission["demo_url"] == demo_input["demo_url"]
    assert submission["notes"] == demo_input["notes"]
    assert "submitted_at" in submission


def test_member_cannot_submit_demo_with_invalid_event(
    signup: Callable[..., httpx.Client],
    connect: Callable[[httpx.Client], dict[str, Any]],
    demo_input: dict[str, str],
) -> None:
    """Submitting with an invalid target event fails validation."""
    client = signup("Test Member")
    creds = connect(client)
    bearer = {"authorization": f"Bearer {creds['token']}"}

    invalid_input = {**demo_input, "target_event": "invalid_event"}
    resp = client.post("/api/actions/submit_demo", json=invalid_input, headers=bearer)
    assert resp.status_code == 422


def test_admin_can_list_all_demo_submissions(
    signup: Callable[..., httpx.Client],
    connect: Callable[[httpx.Client], dict[str, Any]],
    organiser: tuple[httpx.Client, str],
    demo_input: dict[str, str],
) -> None:
    """Organisers can view all demo submissions."""
    admin_client, admin_mcp = organiser
    admin_bearer = {"authorization": f"Bearer {admin_mcp.rsplit('/', 1)[1]}"}

    member = signup("Demo Person")
    creds = connect(member)
    member_bearer = {"authorization": f"Bearer {creds['token']}"}

    member.post("/api/actions/submit_demo", json=demo_input, headers=member_bearer)

    resp = admin_client.post(
        "/api/actions/list_demo_submissions", json={}, headers=admin_bearer
    )
    assert resp.status_code == 200, resp.text

    data = resp.json()
    assert data["count"] >= 1
    assert any(s["demo_title"] == demo_input["demo_title"] for s in data["submissions"])
    assert "target_events" in data


def test_non_admin_cannot_list_demo_submissions(
    signup: Callable[..., httpx.Client],
    connect: Callable[[httpx.Client], dict[str, Any]],
) -> None:
    """Regular members cannot view demo submissions."""
    client = signup("Regular Member")
    creds = connect(client)
    bearer = {"authorization": f"Bearer {creds['token']}"}

    resp = client.post("/api/actions/list_demo_submissions", json={}, headers=bearer)
    assert resp.status_code == 403
    assert resp.json()["detail"]["code"] == "admin_only"


def test_admin_can_filter_submissions_by_event(
    signup: Callable[..., httpx.Client],
    connect: Callable[[httpx.Client], dict[str, Any]],
    organiser: tuple[httpx.Client, str],
    demo_input: dict[str, str],
) -> None:
    """Organisers can filter submissions by target event."""
    admin_client, admin_mcp = organiser
    admin_bearer = {"authorization": f"Bearer {admin_mcp.rsplit('/', 1)[1]}"}

    member = signup("Demo Person 2")
    creds = connect(member)
    member_bearer = {"authorization": f"Bearer {creds['token']}"}

    jan_input = {**demo_input, "demo_title": "Jan Demo", "target_event": "jan_7th"}
    member.post("/api/actions/submit_demo", json=jan_input, headers=member_bearer)

    later_input = {
        **demo_input,
        "demo_title": "Later Demo",
        "target_event": "later_event",
    }
    member.post("/api/actions/submit_demo", json=later_input, headers=member_bearer)

    resp = admin_client.post(
        "/api/actions/list_demo_submissions",
        json={"target_event": "jan_7th"},
        headers=admin_bearer,
    )
    assert resp.status_code == 200
    submissions = resp.json()["submissions"]
    assert all(s["target_event"] == "jan_7th" for s in submissions)
