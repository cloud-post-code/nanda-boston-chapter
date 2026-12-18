"""Browser proof: sign-up, the dashboard shell, logout and sign-in, against the real API."""

import re
import uuid

from playwright.sync_api import Page, expect

PASSWORD = "correct horse battery"


def ui_sign_up(page: Page, base: str, name: str) -> str:
    email = f"{uuid.uuid4().hex[:12]}@example.com"
    page.goto(f"{base}/sign-up")
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Create account").click()
    expect(page).to_have_url(re.compile(r"/hub$"))
    return email


def test_visitor_without_a_session_is_sent_to_sign_in(dashboard_url, page):
    page.goto(f"{dashboard_url}/hub")
    expect(page).to_have_url(re.compile(r"/sign-in"))
    expect(page.get_by_role("button", name="Sign in")).to_be_visible()


def test_sign_up_shows_the_shell_with_the_member(dashboard_url, page):
    email = ui_sign_up(page, dashboard_url, "Ada Lovelace")
    sidebar = page.locator("[data-slot='sidebar'], aside, nav").first
    expect(sidebar).to_be_visible()
    expect(page.get_by_text("Ada Lovelace").first).to_be_visible()
    expect(page.get_by_text(email).first).to_be_visible()
    for item in ("Agent Hub", "Chapter", "Members", "Startups", "Events", "Groups", "Messages"):
        expect(page.get_by_text(item, exact=True).first).to_be_visible()
    me = page.request.get(f"{dashboard_url}/api/auth/me")
    assert me.json()["member"]["email"] == email


def test_logout_then_sign_in_again(dashboard_url, page):
    email = ui_sign_up(page, dashboard_url, "Lo Gout")
    page.get_by_text("Logout", exact=True).first.click()
    expect(page).to_have_url(re.compile(r"/sign-in"))
    assert page.request.get(f"{dashboard_url}/api/auth/me").status == 401
    page.goto(f"{dashboard_url}/hub")
    expect(page).to_have_url(re.compile(r"/sign-in"))

    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    expect(page).to_have_url(re.compile(r"/hub$"))
    expect(page.get_by_text("Lo Gout").first).to_be_visible()


def test_wrong_password_shows_the_error_and_stays_signed_out(dashboard_url, page):
    email = ui_sign_up(page, dashboard_url, "Wrong Pass")
    page.get_by_text("Logout", exact=True).first.click()
    expect(page).to_have_url(re.compile(r"/sign-in"))
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill("not the password")
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_text("Email or password is incorrect").first).to_be_visible()
    assert page.request.get(f"{dashboard_url}/api/auth/me").status == 401
