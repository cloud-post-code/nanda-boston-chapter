"""Proof: the static site's join form records people, and only an admin can read the list."""

import re
import uuid

import httpx
from playwright.sync_api import expect

ADMIN = "organiser@example.com"
PASSWORD = "correct horse battery"


def unique_email() -> str:
    return f"{uuid.uuid4().hex[:12]}@example.com"


def admin_client(app_url: str) -> httpx.Client:
    """The organiser, signed in, with an agent connected (the list is behind the agent gate)."""
    client = httpx.Client(base_url=app_url, timeout=10)
    body = {"email": ADMIN, "password": PASSWORD, "name": "Olive Organiser"}
    if client.post("/api/auth/sign-up", json=body).status_code == 409:
        assert client.post("/api/auth/sign-in", json=body).status_code == 200
    token = client.post("/api/agent-connections", json={"label": "Claude"}).json()["token"]
    activated = client.post(
        "/api/actions/whoami", json={}, headers={"authorization": f"Bearer {token}"}
    )
    assert activated.status_code == 200
    return client


def join_requests(app_url: str) -> list[dict]:
    admin = admin_client(app_url)
    try:
        resp = admin.post("/api/actions/list_join_requests", json={})
        assert resp.status_code == 200, resp.text
        return resp.json()["requests"]
    finally:
        admin.close()


def test_join_is_recorded_once_per_email(app_url):
    email = unique_email()
    first = httpx.post(f"{app_url}/api/join", json={"name": " Ada Lovelace ", "email": email})
    assert first.status_code == 201 and first.json() == {"status": "joined"}
    again = httpx.post(f"{app_url}/api/join", json={"name": "Ada", "email": email.upper()})
    assert again.status_code == 200 and again.json() == {"status": "joined"}
    mine = [r for r in join_requests(app_url) if r["email"] == email]
    assert len(mine) == 1
    assert mine[0]["name"] == "Ada Lovelace" and mine[0]["joined_at"]


def test_bad_input_and_bots_store_nothing(app_url):
    before = len(join_requests(app_url))
    assert (
        httpx.post(f"{app_url}/api/join", json={"name": "", "email": unique_email()}).status_code
        == 422
    )
    assert (
        httpx.post(f"{app_url}/api/join", json={"name": "No Email", "email": "nope"}).status_code
        == 422
    )
    bot = {"name": "Bot", "email": unique_email(), "website": "https://spam.example"}
    assert httpx.post(f"{app_url}/api/join", json=bot).status_code == 201
    assert len(join_requests(app_url)) == before


def test_only_an_admin_can_read_the_list(app_url, signup, connect):
    visitor = httpx.post(f"{app_url}/api/actions/list_join_requests", json={})
    assert visitor.status_code == 401
    member = signup("Mallory Member")
    token = connect(member)["token"]
    refused = member.post(
        "/api/actions/list_join_requests", json={}, headers={"authorization": f"Bearer {token}"}
    )
    assert refused.status_code == 403
    assert refused.json()["detail"]["code"] == "admin_only"


def test_browsers_may_join_only_from_the_static_site(app_url, static_site_url):
    def preflight(origin: str) -> httpx.Response:
        headers = {
            "origin": origin,
            "access-control-request-method": "POST",
            "access-control-request-headers": "content-type",
        }
        return httpx.options(f"{app_url}/api/join", headers=headers)

    allowed = preflight(static_site_url)
    assert allowed.headers.get("access-control-allow-origin") == static_site_url
    assert "access-control-allow-credentials" not in allowed.headers
    assert "access-control-allow-origin" not in preflight("https://elsewhere.example").headers


def test_visitor_joins_from_the_static_site(app_url, static_site_url, page):
    page.goto(f"{static_site_url}/", wait_until="networkidle")
    assert "Boston" in page.locator("#top").inner_text()
    hrefs = page.locator("a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
    assert not [h for h in hrefs if h and ("sign-in" in h or "sign-up" in h)]
    assert page.get_by_text("Member sign in").count() == 0

    page.get_by_role("link", name=re.compile("Join chapter", re.I)).first.click()
    expect(page).to_have_url(f"{static_site_url}/join.html")
    page.get_by_role("button", name="Join the chapter").click()  # empty: refused in the page
    expect(page.get_by_test_id("join-done")).to_be_hidden()

    email = unique_email()
    page.get_by_label("Name", exact=True).fill("Paul Revere")
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_role("button", name="Join the chapter").click()
    expect(page.get_by_test_id("join-done")).to_be_visible()
    expect(page.get_by_test_id("join-done")).to_contain_text("Paul")

    mine = [r for r in join_requests(app_url) if r["email"] == email]
    assert len(mine) == 1 and mine[0]["name"] == "Paul Revere"
    assert mine[0]["source"] == static_site_url


def test_admin_sees_join_requests_in_the_dashboard(dashboard_url, page, signup, connect):
    email = unique_email()
    assert (
        httpx.post(
            f"{dashboard_url}/api/join", json={"name": "Abigail Adams", "email": email}
        ).status_code
        == 201
    )
    admin_client(dashboard_url).close()
    signed_in = page.request.post(
        f"{dashboard_url}/api/auth/sign-in", data={"email": ADMIN, "password": PASSWORD}
    )
    assert signed_in.status == 200
    page.goto(f"{dashboard_url}/hub")
    page.get_by_role("link", name="Join requests").first.click()
    expect(page).to_have_url(f"{dashboard_url}/signups")
    row = page.get_by_role("row").filter(has_text=email)
    expect(row).to_contain_text("Abigail Adams")


def test_member_has_no_join_requests_link(dashboard_url, browser, signup, connect):
    member = signup("Mallory Member")
    token = connect(member)["token"]
    member.post("/api/actions/whoami", json={}, headers={"authorization": f"Bearer {token}"})
    context = browser.new_context()
    context.add_cookies(
        [{"name": "nanda_session", "value": member.cookies["nanda_session"], "url": dashboard_url}]
    )
    tab = context.new_page()
    tab.goto(f"{dashboard_url}/hub")
    expect(tab.get_by_role("link", name="Members").first).to_be_visible()
    assert tab.get_by_role("link", name="Join requests").count() == 0
    context.close()
