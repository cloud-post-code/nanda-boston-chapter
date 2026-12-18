"""Browser proof: the Agent Hub gate, the connect flow, automatic unlock, prompt launch
links, a directory introduction and revoke-relock. The agent side is a real MCP client."""

import re
import uuid
from urllib.parse import unquote

from playwright.sync_api import Locator, Page, expect

PASSWORD = "correct horse battery"
GREETING = re.compile(r"Good (morning|afternoon|evening), Grace!")


def ui_sign_up(page: Page, base: str, name: str) -> str:
    email = f"{uuid.uuid4().hex[:12]}@example.com"
    page.goto(f"{base}/sign-up")
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Create account").click()
    expect(page.get_by_role("heading", name="Connect your agent")).to_be_visible()
    return email


def text_of(locator: Locator) -> str:
    tag = locator.evaluate("e => e.tagName.toLowerCase()")
    return locator.input_value() if tag in ("input", "textarea") else locator.inner_text()


def connect_claude(page: Page) -> str:
    """Walk the connect flow for Claude and return the connector URL shown to the member."""
    page.get_by_test_id("provider-claude").click()
    page.get_by_role("button", name="Create connection").click()
    url = text_of(page.get_by_test_id("connector-url")).strip()
    assert "/mcp/nbc_" in url
    expect(page.get_by_test_id("waiting-for-agent")).to_be_visible()
    return url


def unlocked_member(page: Page, base: str, mcp) -> str:
    ui_sign_up(page, base, "Grace Hopper")
    url = connect_claude(page)
    form = {
        "name": "Grace Hopper",
        "headline": "Compiler founder",
        "offers": ["compiler reviews"],
        "needs": ["seed investors"],
        "confirmed_by_person": True,
    }
    assert mcp.call(url, "submit_membership_form", form)["is_error"] is False
    expect(page.get_by_role("heading", name=GREETING)).to_be_visible()
    return url


def test_everything_is_locked_until_an_agent_connects(dashboard_url, page):
    ui_sign_up(page, dashboard_url, "Grace Hopper")
    for path in ("/members", "/startups", "/events", "/messages", "/polls"):
        page.goto(f"{dashboard_url}{path}")
        expect(page).to_have_url(re.compile(r"/hub$"))
        expect(page.get_by_role("heading", name="Connect your agent")).to_be_visible()
    locked = page.locator("[aria-disabled='true']").filter(has_text="Members")
    expect(locked.first).to_be_visible()
    for provider in ("claude", "chatgpt", "muse", "instinct", "other"):
        expect(page.get_by_test_id(f"provider-{provider}")).to_be_visible()


def test_prompt_based_agents_get_a_paste_in_prompt(dashboard_url, page):
    ui_sign_up(page, dashboard_url, "Grace Hopper")
    page.get_by_test_id("provider-muse").click()
    page.get_by_role("button", name="Create connection").click()
    prompt = text_of(page.get_by_test_id("paste-prompt"))
    assert f"{dashboard_url}/skill.md" in prompt
    assert re.search(r"nbc_[\w-]{20,}", prompt)


def test_hub_unlocks_by_itself_when_the_agent_calls(dashboard_url, page, mcp):
    ui_sign_up(page, dashboard_url, "Grace Hopper")
    url = connect_claude(page)
    assert mcp.call(url, "whoami")["member"]["name"] == "Grace Hopper"
    expect(page.get_by_role("heading", name=GREETING)).to_be_visible()
    expect(page.locator("[aria-disabled='true']").filter(has_text="Members")).to_have_count(0)
    expect(page.get_by_text("membership form isn't filled in yet")).to_be_visible()
    row = page.get_by_test_id("connection-row").first
    expect(row).to_contain_text("Claude")

    page.get_by_role("link", name="Members").first.click()
    expect(page).to_have_url(re.compile(r"/members"))
    expect(page.get_by_role("heading", name="Member directory")).to_be_visible()


def test_prompt_cards_launch_the_members_agent(dashboard_url, page, mcp):
    unlocked_member(page, dashboard_url, mcp)
    for card_id in ("onboard", "find_people", "inbox", "events", "startup", "profile"):
        expect(page.get_by_test_id(f"prompt-card-{card_id}")).to_be_visible()
    card = page.get_by_test_id("prompt-card-find_people")
    claude = card.get_by_role("link", name="Open in Claude").get_attribute("href")
    chatgpt = card.get_by_role("link", name="Open in ChatGPT").get_attribute("href")
    assert claude.startswith("https://claude.ai/new?q=")
    assert chatgpt.startswith("https://chatgpt.com/?q=")
    prompt = unquote(claude.split("?q=")[1])
    assert "Project NANDA Boston" in prompt and "find the members" in prompt
    expect(card.get_by_role("link", name="Open in Muse")).to_have_count(0)


def test_introduction_requested_in_the_directory_reaches_the_other_agent(
    dashboard_url, page, mcp, signup, connect
):
    other = signup(name="Hedy Lamarr")
    other_url = connect(other)["mcp_url"]
    other_form = {
        "name": "Hedy Lamarr",
        "headline": "Radio inventor",
        "offers": ["spread spectrum radio"],
        "needs": ["agent builders"],
        "confirmed_by_person": True,
    }
    other_id = mcp.call(other_url, "submit_membership_form", other_form)["member"]["id"]
    unlocked_member(page, dashboard_url, mcp)

    page.goto(f"{dashboard_url}/members")
    cards = page.get_by_test_id("member-card").filter(has_text="Radio inventor")
    card = cards.filter(has_text="spread spectrum radio").first
    expect(card).to_be_visible()
    card.get_by_role("button", name="Connect").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("textbox").fill("Grace wants to compare notes on radios.")
    dialog.get_by_role("button", name="Send request").click()
    expect(dialog).to_be_hidden()

    inbox = mcp.call(other_url, "check_inbox")
    notes = [r["note"] for r in inbox["introduction_requests"]]
    assert notes == ["Grace wants to compare notes on radios."]
    assert inbox["introduction_requests"][0]["requested_via_agent"] is False
    statuses = other.post("/api/actions/list_connections", json={}).json()
    assert len(statuses["incoming"]) == 1 and other_id


def test_revoking_the_only_agent_locks_the_dashboard_again(dashboard_url, page, mcp):
    unlocked_member(page, dashboard_url, mcp)
    row = page.get_by_test_id("connection-row").first
    row.get_by_role("button", name="Revoke").click()
    confirm = page.get_by_role("alertdialog").or_(page.get_by_role("dialog"))
    confirm.get_by_role("button", name="Revoke").click()
    expect(page.get_by_role("heading", name="Connect your agent")).to_be_visible()
    me = page.request.get(f"{dashboard_url}/api/auth/me").json()
    assert me["agent_ready"] is False
    page.goto(f"{dashboard_url}/members")
    expect(page).to_have_url(re.compile(r"/hub$"))


def test_every_module_page_shows_what_the_agent_created(dashboard_url, page, mcp, organiser):
    url = unlocked_member(page, dashboard_url, mcp)
    tag = uuid.uuid4().hex[:6]
    mcp.call(url, "register_startup", {"name": f"Startup {tag}", "stage": "seed"})
    mcp.call(
        organiser[1],
        "create_event",
        {"title": f"Event {tag}", "starts_at": "2031-05-01T18:00:00-04:00"},
    )
    mcp.call(url, "create_group", {"name": f"Group {tag}"})
    mcp.call(url, "create_poll", {"question": f"Poll {tag}?", "options": ["Yes", "No"]})
    mcp.call(url, "send_invite", {"email": f"invitee-{tag}@example.com"})
    pages = {
        "/startups": ("Startups", f"Startup {tag}"),
        "/events": ("Events", f"Event {tag}"),
        "/groups": ("Groups", f"Group {tag}"),
        "/polls": ("Community polls", f"Poll {tag}?"),
        "/members": ("Member directory", "Compiler founder"),
        "/messages": ("Messages", "No conversations yet"),
        "/chapter": (None, "Project NANDA Boston"),
        "/profile": (None, "compiler reviews"),
    }
    for path, (heading, text) in pages.items():
        page.goto(f"{dashboard_url}{path}")
        expect(page).to_have_url(re.compile(re.escape(path)))
        if heading:
            expect(page.get_by_role("heading", name=heading, exact=True).first).to_be_visible()
        expect(page.get_by_text(text).first).to_be_visible()
    page.goto(f"{dashboard_url}/invites")
    expect(page.get_by_role("heading", name="Invites & referrals")).to_be_visible()
    page.get_by_role("tab", name="My Invitations").click()
    expect(page.get_by_text(f"invitee-{tag}@example.com").first).to_be_visible()

    page.goto(f"{dashboard_url}/polls")
    question = page.get_by_text(f"Poll {tag}?").first
    card = question.locator("xpath=ancestor::*[.//button[@aria-pressed]][1]")
    card.get_by_role("button", name=re.compile("^Yes")).click()
    expect(page.get_by_text("1 vote").first).to_be_visible()
    polls = page.request.post(f"{dashboard_url}/api/actions/list_polls", data={}).json()["polls"]
    mine = next(p for p in polls if p["question"] == f"Poll {tag}?")
    assert mine["my_vote"] == 0 and mine["total_votes"] == 1
