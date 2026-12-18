"""Proof: only organisers create events, by REST, MCP or the dashboard."""

import uuid

from playwright.sync_api import expect

ADMIN_TOOLS = {"create_event", "list_join_requests"}
START = "2031-06-01T18:00:00-04:00"


def titles(client) -> list[str]:
    events = client.post("/api/actions/list_events", json={}).json()["events"]
    return [e["title"] for e in events]


def member_with_agent(signup, connect):
    member = signup("Mallory Member")
    made = connect(member)
    bearer = {"authorization": f"Bearer {made['token']}"}
    assert member.post("/api/actions/whoami", json={}, headers=bearer).status_code == 200
    return member, made["mcp_url"]


def test_member_cannot_create_events_by_rest_or_mcp(signup, connect, mcp):
    member, url = member_with_agent(signup, connect)
    title = f"Sneaky {uuid.uuid4().hex[:6]}"
    refused = member.post("/api/actions/create_event", json={"title": title, "starts_at": START})
    assert refused.status_code == 403
    assert refused.json()["detail"]["code"] == "admin_only"
    via_agent = mcp.call(url, "create_event", {"title": title, "starts_at": START})
    assert via_agent["is_error"] is True and via_agent["error"]["code"] == "admin_only"
    assert title not in titles(member)


def test_admin_creates_events_and_members_see_them(organiser, signup, connect, mcp):
    admin, admin_url = organiser
    member, _ = member_with_agent(signup, connect)
    first, second = (f"Organised {uuid.uuid4().hex[:6]}" for _ in range(2))
    made = admin.post("/api/actions/create_event", json={"title": first, "starts_at": START})
    assert made.status_code == 200, made.text
    assert (
        mcp.call(admin_url, "create_event", {"title": second, "starts_at": START})["is_error"]
        is False
    )
    assert {first, second} <= set(titles(member))


def test_admin_tools_are_listed_only_for_admins(organiser, signup, connect, mcp):
    admin, admin_url = organiser
    member, url = member_with_agent(signup, connect)
    assert not ADMIN_TOOLS & set(mcp.tools(url))
    assert ADMIN_TOOLS <= set(mcp.tools(admin_url))
    assert "list_events" in mcp.tools(url) and "rsvp_event" in mcp.tools(url)

    def listed(client) -> set[str]:
        return {a["name"] for a in client.get("/api/actions").json()["actions"]}

    assert not ADMIN_TOOLS & listed(member)
    assert ADMIN_TOOLS <= listed(admin)


def test_only_admins_get_the_create_event_button(
    dashboard_url, browser, organiser, signup, connect
):
    admin, _ = organiser
    member, _ = member_with_agent(signup, connect)
    title = f"From the form {uuid.uuid4().hex[:6]}"
    for client, is_admin in ((member, False), (admin, True)):
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        cookie = client.cookies["nanda_session"]
        context.add_cookies([{"name": "nanda_session", "value": cookie, "url": dashboard_url}])
        tab = context.new_page()
        tab.goto(f"{dashboard_url}/events")
        expect(tab.get_by_role("heading", name="Events", exact=True)).to_be_visible()
        expect(tab.get_by_text("Show past events")).to_be_visible()
        button = tab.get_by_role("button", name="Create Event")
        if is_admin:
            button.click()
            dialog = tab.get_by_role("dialog")
            dialog.get_by_label("Title", exact=False).first.fill(title)
            dialog.locator("input[type='date']").first.fill("2031-06-01")
            dialog.locator("input[type='time']").first.fill("18:00")
            dialog.get_by_role("button", name="Create event").click()
            expect(tab.get_by_text(title).first).to_be_visible()
        else:
            assert button.count() == 0
        context.close()
    assert title in titles(member)
