"""Browser proof: the landing page needs no API, and each service is packaged for Railway."""

import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parents[5]
SECTIONS = ["top", "about", "agents", "events", "leaders", "join", "faq"]
ALLOWED_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


def test_site_renders_every_section_without_calling_the_api(site_url, page):
    requested, failed = [], []
    page.on("request", lambda r: requested.append(r.url))
    page.on("requestfailed", lambda r: failed.append(r.url))
    page.on("response", lambda r: failed.append(r.url) if r.status >= 400 else None)
    page.goto(site_url, wait_until="networkidle")

    for section in SECTIONS:
        assert page.locator(f"#{section}").count() == 1, section
    assert page.get_by_role("heading", level=1).first.inner_text().strip()
    assert "Boston" in page.locator("#top").inner_text()
    assert failed == []
    site_host = urlparse(site_url).netloc
    for url in requested:
        assert urlparse(url).netloc in {site_host, *ALLOWED_HOSTS}, f"unexpected request {url}"
        assert not urlparse(url).path.startswith("/api"), f"landing page called the API: {url}"
    page.locator("footer img").first.scroll_into_view_if_needed()  # lazy-loaded
    page.wait_for_function("() => document.querySelector('footer img').naturalWidth > 0")
    assert failed == []
    broken = page.evaluate(
        "() => [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)"
    )
    assert broken == []


def test_join_links_open_the_member_pages_on_the_same_site(site_url, browser):
    context = browser.new_context(java_script_enabled=False)  # plain links, no script needed
    tab = context.new_page()
    tab.goto(site_url)
    links = tab.locator("a[href^='/sign-']")
    assert links.count() >= 3
    hrefs = {links.nth(i).get_attribute("href") for i in range(links.count())}
    assert hrefs == {"/sign-up", "/sign-in"}
    context.close()


def test_council_is_placeholder_and_agent_section_explains_joining(site_url, page):
    page.goto(site_url)
    council = page.locator("#leaders").inner_text()
    assert council.count("To be announced") >= 6
    agents = page.locator("#agents").inner_text()
    for name in ("Claude", "ChatGPT", "Muse", "Instinct"):
        assert name in agents
    assert "NANDA Index" in agents


def test_site_is_usable_on_a_phone(site_url, browser):
    context = browser.new_context(viewport={"width": 375, "height": 812})
    tab = context.new_page()
    tab.goto(site_url, wait_until="networkidle")
    overflow = tab.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 0
    context.close()


def test_each_service_is_packaged_for_railway():
    plan = (ROOT / ".railway" / "railway.ts").read_text()
    for name in (
        'postgres("Postgres")',
        'service("app"',
        'service("chapter"',
        '"/data": chapterData',
    ):
        assert name in plan, name
    assert plan.count('healthcheck: "/health"') == 2
    assert "DATABASE_URL: db.env.DATABASE_URL" in plan
    for folder in (ROOT, ROOT / "chapter"):
        assert (folder / "Dockerfile").is_file()
        assert not (folder / "railway.json").exists(), "Railway no longer reads railway.json"
    chapter = (ROOT / "chapter" / "Dockerfile").read_text()
    assert re.search(r"KIT_COMMIT=[0-9a-f]{40}\b", chapter), (
        "chapter kit must be pinned to a commit"
    )
    app = (ROOT / "Dockerfile").read_text()
    assert "COPY site ./site" in app and "SITE_DIR=/srv/site" in app
    assert "chmod -R a+rX /srv/site /srv/dist" in app, "served files must be world-readable"


def test_upcoming_events_show_the_2027_kickoff(site_url, page):
    page.goto(site_url)
    events = page.locator("#events")
    text = events.inner_text()
    for part in ("kicking off 2027", "Thu, Jan 7", "6:00", "7:30 PM ET", "Online"):
        assert part.lower() in text.lower(), part
    assert "to be announced" not in text.lower()
    assert events.locator("time").get_attribute("datetime") == "2027-01-07T18:00-05:00"
    flyer = events.locator("img")
    flyer.scroll_into_view_if_needed()
    page.wait_for_function("() => document.querySelector('#events img').naturalWidth > 0")
    assert "2027" in flyer.get_attribute("alt")
