"""Browser proof: the landing page and the dashboard are one site on one address."""

import re
import uuid
from urllib.parse import urlparse

import httpx
from playwright.sync_api import expect

FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


def test_root_is_the_landing_page_and_calls_no_api(dashboard_url, page):
    requested, failed = [], []
    page.on("request", lambda r: requested.append(r.url))
    page.on("response", lambda r: failed.append(r.url) if r.status >= 400 else None)
    page.goto(f"{dashboard_url}/", wait_until="networkidle")

    expect(page).to_have_url(re.compile(r"/$"))
    assert "Boston" in page.locator("#top").inner_text()
    assert page.locator("#leaders").inner_text().count("To be announced") >= 6
    assert failed == []
    host = urlparse(dashboard_url).netloc
    for url in requested:
        parsed = urlparse(url)
        assert parsed.netloc in {host, *FONT_HOSTS}, url
        assert not parsed.path.startswith("/api"), url
    styled = page.evaluate("() => getComputedStyle(document.body).fontFamily")
    assert "Poppins" in styled


def test_visitor_joins_from_the_landing_page_and_lands_on_the_hub(dashboard_url, page):
    page.goto(f"{dashboard_url}/")
    page.get_by_role("link", name=re.compile("Join chapter", re.I)).first.click()
    expect(page).to_have_url(f"{dashboard_url}/sign-up")
    page.get_by_label("Name", exact=True).fill("Paul Revere")
    page.get_by_label("Email", exact=True).fill(f"{uuid.uuid4().hex[:12]}@example.com")
    page.get_by_label("Password", exact=True).fill("correct horse battery")
    page.get_by_role("button", name="Create account").click()
    expect(page).to_have_url(f"{dashboard_url}/hub")
    expect(page.get_by_role("heading", name="Connect your agent")).to_be_visible()

    page.goto(f"{dashboard_url}/hub")  # a deep link and a reload both work
    expect(page.get_by_role("heading", name="Connect your agent")).to_be_visible()
    page.get_by_test_id("home-link").first.click()
    expect(page).to_have_url(f"{dashboard_url}/")
    assert "Boston" in page.locator("#top").inner_text()


def test_sign_in_link_works_without_javascript(dashboard_url, browser):
    context = browser.new_context(java_script_enabled=False)
    tab = context.new_page()
    tab.goto(f"{dashboard_url}/")
    hrefs = tab.locator("a[href^='/sign-']").evaluate_all("els => els.map(e => e.pathname)")
    assert "/sign-in" in hrefs and "/sign-up" in hrefs
    context.close()


def test_signed_out_dashboard_pages_go_to_sign_in(dashboard_url, page):
    for path in ("/hub", "/members"):
        page.goto(f"{dashboard_url}{path}")
        expect(page).to_have_url(f"{dashboard_url}/sign-in")


def test_api_paths_never_fall_through_to_a_page(dashboard_url):
    missing = httpx.get(f"{dashboard_url}/api/no-such-thing")
    assert missing.status_code == 404
    assert missing.json()["detail"]["code"] == "not_found"
    for path in ("/", "/hub"):  # pages are revalidated, so a deploy shows up at once
        assert httpx.get(f"{dashboard_url}{path}").headers["cache-control"] == "no-cache"
    assert httpx.get(f"{dashboard_url}/health").json()["status"] == "ok"
    assert "Boston" in httpx.get(f"{dashboard_url}/skill.md").text


def test_paths_cannot_escape_the_served_folders(dashboard_url):
    for path in (
        "/..%2f..%2fbackend%2f.env",
        "/%2e%2e/%2e%2e/README.md",
        "/assets/..%2f..%2fDockerfile",
    ):
        body = httpx.get(f"{dashboard_url}{path}").text
        assert "DATABASE_URL" not in body
        assert "FROM node" not in body
        assert "## Run it" not in body


def test_a_missing_file_is_404_not_the_dashboard_page(dashboard_url):
    """A stale page asking for a script that is gone must not get HTML back as that script."""
    for path in ("/assets/index-gone.js", "/assets/gone.css", "/gone.png"):
        resp = httpx.get(f"{dashboard_url}{path}")
        assert resp.status_code == 404, path
        assert "text/html" not in resp.headers["content-type"], path
    assert httpx.get(f"{dashboard_url}/sign-up?invite=a.b").status_code == 200


def test_a_stale_page_recovers_by_reloading(dashboard_url, page):
    """A page cached from before a release points at scripts that no longer exist."""
    fresh = httpx.get(f"{dashboard_url}/sign-up").text
    stale = re.sub(r"/assets/index-[\w-]+\.js", "/assets/index-gone.js", fresh)
    assert stale != fresh
    served = []

    def once_stale(route):
        served.append(1)
        if len(served) == 1:
            route.fulfill(body=stale, content_type="text/html")
        else:
            route.continue_()

    page.route(f"{dashboard_url}/sign-up", once_stale)
    page.goto(f"{dashboard_url}/sign-up")
    expect(page.get_by_role("button", name="Create account")).to_be_visible()
