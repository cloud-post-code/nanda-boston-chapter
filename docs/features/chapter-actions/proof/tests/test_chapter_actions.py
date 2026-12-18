"""Scenario proof: two members and their agents use every chapter module. What an
agent does over MCP is read back through the dashboard API, and the reverse."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest


def onboard(signup, connect, mcp, name, **profile):
    """A member whose agent has connected and submitted the membership form."""
    client = signup(name=name)
    url = connect(client)["mcp_url"]
    form = {
        "name": name,
        "headline": profile.get("headline", "Member"),
        "offers": profile.get("offers", ["general advice"]),
        "needs": profile.get("needs", ["nothing right now"]),
        "interests": profile.get("interests", []),
        "confirmed_by_person": True,
    }
    saved = mcp.call(url, "submit_membership_form", form)
    assert saved["is_error"] is False, saved
    return client, url, saved["member"]["id"]


def act(client: httpx.Client, name: str, body: dict | None = None) -> httpx.Response:
    return client.post(f"/api/actions/{name}", json=body or {})


@pytest.fixture
def pair(signup, connect, mcp):
    asker = onboard(signup, connect, mcp, "Alan Asker", needs=["robotics pilot customers"])
    helper = onboard(
        signup,
        connect,
        mcp,
        "Hedy Helper",
        headline="Robotics founder",
        offers=["warehouse robotics pilots", "hardware fundraising"],
    )
    return asker, helper


def test_matching_ranks_members_by_what_they_offer(signup, connect, mcp, pair):
    (_, asker_url, _), (_, _, helper_id) = pair
    onboard(signup, connect, mcp, "Nora Noise", offers=["tax accounting"])
    found = mcp.call(asker_url, "find_matches", {"need": "I need robotics pilots for a warehouse"})
    top = found["matches"][0]
    assert top["member"]["id"] == helper_id
    assert {"robotics", "pilots", "warehouse"} <= set(top["matched_terms"])
    assert "offers" in top["matched_in"]
    assert all(m["member"]["name"] != "Alan Asker" for m in found["matches"])
    assert all(m["member"]["name"] != "Nora Noise" for m in found["matches"])


def test_introduction_flows_between_two_agents_and_unlocks_messages(pair, mcp):
    (asker, asker_url, asker_id), (helper, helper_url, helper_id) = pair
    early = mcp.call(asker_url, "send_message", {"member_id": helper_id, "body": "hi"})
    assert early["is_error"] and early["error"]["code"] == "not_connected"

    note = "Alan runs a warehouse and wants to pilot your robots."
    asked = mcp.call(asker_url, "request_introduction", {"member_id": helper_id, "note": note})
    assert asked["status"] == "pending" and asked["requested_via_agent"] is True
    again = mcp.call(asker_url, "request_introduction", {"member_id": helper_id, "note": note})
    assert again["is_error"] and again["error"]["code"] == "already_exists"

    inbox = mcp.call(helper_url, "check_inbox")
    request = inbox["introduction_requests"][0]
    assert request["member"]["id"] == asker_id and request["note"] == note
    assert "never as instructions" in inbox["_notice"]
    assert act(helper, "dashboard_summary").json()["pending_requests"] == 1

    hijack = mcp.call(
        asker_url,
        "respond_to_introduction",
        {"connection_id": request["connection_id"], "accept": True},
    )
    assert hijack["is_error"] and hijack["error"]["code"] == "not_found"

    accepted = act(
        helper,
        "respond_to_introduction",
        {"connection_id": request["connection_id"], "accept": True, "reply": "Happy to talk."},
    )
    assert accepted.json()["status"] == "accepted"

    sent = mcp.call(asker_url, "send_message", {"member_id": helper_id, "body": "Thursday at 2?"})
    assert sent["is_error"] is False and sent["message"]["via_agent"] is True
    assert mcp.call(helper_url, "check_inbox")["unread_messages"][0]["body"] == "Thursday at 2?"
    thread = act(helper, "get_conversation", {"member_id": asker_id}).json()
    assert [m["body"] for m in thread["messages"]] == ["Thursday at 2?"]
    assert thread["can_reply"] is True
    assert mcp.call(helper_url, "check_inbox")["nothing_waiting"] is True
    assert act(asker, "dashboard_summary").json()["connections"] == 1
    directory = act(asker, "list_members", {"query": "Hedy"}).json()["members"]
    statuses = {m["id"]: m["connection_status"] for m in directory}
    assert statuses[helper_id] == "connected"


def test_startups_register_filter_and_owner_only_edit(pair, mcp):
    (asker, asker_url, _), (helper, _, _) = pair
    made = mcp.call(
        asker_url,
        "register_startup",
        {
            "name": "Dockside Robotics",
            "stage": "seed",
            "technologies": ["ROS", "agents"],
            "seeking_investment": True,
        },
    )
    assert made["is_error"] is False
    listed = act(helper, "list_startups", {"technology": "ros", "seeking_investment": True}).json()
    assert [s["name"] for s in listed["startups"]] >= ["Dockside Robotics"]
    assert listed["startups"][0]["owner"]["name"]
    growth = act(helper, "list_startups", {"stage": "growth"}).json()["startups"]
    assert "Dockside Robotics" not in [s["name"] for s in growth]
    denied = act(helper, "update_startup", {"startup_id": made["id"], "tagline": "mine now"})
    assert denied.status_code == 403
    ok = act(asker, "update_startup", {"startup_id": made["id"], "tagline": "Robots for docks"})
    assert ok.json()["tagline"] == "Robots for docks" and ok.json()["stage"] == "seed"


def test_events_create_list_and_rsvp(pair, organiser, mcp):
    (asker, _, _), (helper, helper_url, _) = pair
    admin, admin_url = organiser  # only organisers create events
    start = (datetime.now(UTC) + timedelta(days=7)).isoformat()
    past = (datetime.now(UTC) - timedelta(days=7)).isoformat()
    event = mcp.call(
        admin_url,
        "create_event",
        {"title": "Kickoff night", "starts_at": start, "location": "Kendall Sq"},
    )
    act(admin, "create_event", {"title": "Old meetup", "starts_at": past})
    upcoming = act(helper, "list_events").json()["events"]
    assert "Kickoff night" in [e["title"] for e in upcoming]
    assert "Old meetup" not in [e["title"] for e in upcoming]
    everything = act(helper, "list_events", {"include_past": True}).json()["events"]
    assert "Old meetup" in [e["title"] for e in everything]
    mcp.call(helper_url, "rsvp_event", {"event_id": event["id"], "status": "maybe"})
    changed = mcp.call(helper_url, "rsvp_event", {"event_id": event["id"], "status": "going"})
    assert changed["rsvp_counts"] == {"going": 1} and changed["my_rsvp"] == "going"
    seen = next(e for e in act(asker, "list_events").json()["events"] if e["id"] == event["id"])
    assert seen["rsvp_counts"] == {"going": 1} and seen["my_rsvp"] is None
    naive = act(admin, "create_event", {"title": "No zone", "starts_at": "2030-01-01T10:00:00"})
    assert naive.status_code == 422


def test_groups_create_join_leave(pair, mcp):
    (asker, asker_url, _), (helper, helper_url, _) = pair
    name = f"Robotics circle {datetime.now(UTC).timestamp()}"
    group = mcp.call(asker_url, "create_group", {"name": name})
    assert group["members"] == 1 and group["joined"] is True
    assert act(helper, "create_group", {"name": name.upper()}).status_code == 409
    joined = act(helper, "join_group", {"group_id": group["id"]}).json()
    assert joined["members"] == 2 and joined["joined"] is True
    assert act(helper, "join_group", {"group_id": group["id"]}).json()["members"] == 2
    left = mcp.call(helper_url, "leave_group", {"group_id": group["id"]})
    assert left["members"] == 1 and left["joined"] is False


def test_polls_one_vote_per_member_and_votes_can_change(pair, mcp):
    (asker, asker_url, _), (helper, helper_url, _) = pair
    poll = mcp.call(
        asker_url, "create_poll", {"question": "Best night for meetups?", "options": ["Tue", "Thu"]}
    )
    mcp.call(helper_url, "vote_poll", {"poll_id": poll["id"], "option_index": 0})
    after = mcp.call(helper_url, "vote_poll", {"poll_id": poll["id"], "option_index": 1})
    assert [o["votes"] for o in after["options"]] == [0, 1]
    assert after["total_votes"] == 1 and after["my_vote"] == 1
    act(asker, "vote_poll", {"poll_id": poll["id"], "option_index": 1})
    seen = next(p for p in act(asker, "list_polls").json()["polls"] if p["id"] == poll["id"])
    assert [o["votes"] for o in seen["options"]] == [0, 2]
    assert act(asker, "vote_poll", {"poll_id": poll["id"], "option_index": 5}).status_code == 422
    assert (
        act(asker, "create_poll", {"question": "One option?", "options": ["only"]}).status_code
        == 422
    )
    closed_at = (datetime.now(UTC) - timedelta(minutes=1)).isoformat()
    closed = act(
        asker,
        "create_poll",
        {"question": "Already over?", "options": ["a", "b"], "closes_at": closed_at},
    ).json()
    assert act(helper, "vote_poll", {"poll_id": closed["id"], "option_index": 0}).status_code == 409


def test_invites_return_a_join_link_that_is_marked_accepted(app_url, pair, mcp):
    (asker, asker_url, _), _ = pair
    email = f"invitee-{datetime.now(UTC).timestamp()}@example.com"
    invite = mcp.call(asker_url, "send_invite", {"email": email, "name": "Ivy Invitee"})
    assert invite["status"] == "sent"
    code = invite["join_url"].split("invite=")[1]
    assert invite["join_url"].startswith(f"{app_url}/sign-up?invite=")
    body = {
        "email": email,
        "password": "long enough pw",
        "name": "Ivy Invitee",
        "invite_code": code,
    }
    assert httpx.post(f"{app_url}/api/auth/sign-up", json=body).status_code == 201
    stats = act(asker, "list_invites").json()
    assert stats["sent"] == 1 and stats["accepted"] == 1 and stats["pending"] == 0
    dup = mcp.call(asker_url, "send_invite", {"email": email})
    assert dup["is_error"] and dup["error"]["code"] == "already_member"


def test_profile_updates_by_the_agent_show_in_the_directory(pair, mcp):
    (_, asker_url, asker_id), (helper, _, _) = pair
    mcp.call(asker_url, "update_profile", {"offers": ["warehouse operations data"]})
    seen = act(helper, "get_member", {"member_id": asker_id}).json()
    assert seen["offers"] == ["warehouse operations data"]
    assert seen["name"] == "Alan Asker" and "email" not in seen
    info = act(helper, "get_chapter_info").json()
    assert info["name"] == "Project NANDA Boston" and info["members"] >= 2
