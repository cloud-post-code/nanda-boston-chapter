"""Scenario proof: a member connects an agent, the agent fills the membership form
through MCP (official client SDK), and the dashboard unlocks. No mocks."""

import httpx

FORM = {
    "name": "Grace Hopper",
    "headline": "Founder at Compilers Inc",
    "organisation": "Compilers Inc",
    "location": "Cambridge, MA",
    "bio": "Grace builds compilers for agent runtimes.",
    "interests": ["agent protocols", "compilers"],
    "offers": ["compiler design reviews", "intros to Navy research labs"],
    "needs": ["seed investors in developer tools"],
    "agent_platform": "Claude",
    "agent_name": "Ada",
    "nanda_address": "gracehopperexamplecom@inkboxmail.com",
    "chapter_agent_id": "grace-hopper",
}


def test_dashboard_is_locked_until_an_agent_connects(signup):
    client = signup()
    locked = client.post("/api/actions/list_members", json={})
    assert locked.status_code == 403
    assert locked.json()["detail"]["code"] == "agent_required"
    assert client.post("/api/actions/whoami", json={}).status_code == 200
    hub = client.get("/api/agent-hub").json()
    assert hub["agent_ready"] is False
    assert {p["id"] for p in hub["providers"]} >= {"claude", "chatgpt", "muse", "instinct"}


def test_issuing_a_connection_does_not_unlock_until_the_agent_calls(signup, connect):
    client = signup()
    issued = connect(client)
    assert issued["token"].startswith("nbc_")
    assert issued["mcp_url"].endswith("/mcp/" + issued["token"])
    assert issued["token"] in issued["paste_prompt"]
    assert issued["connection"]["status"] == "pending"
    hub = client.get("/api/agent-hub").json()
    assert hub["agent_ready"] is False
    assert issued["token"] not in str(hub)
    assert client.post("/api/actions/list_members", json={}).status_code == 403


def test_first_mcp_call_activates_the_connection_and_unlocks(signup, connect, mcp):
    client = signup(name="Grace Hopper")
    issued = connect(client)
    who = mcp.call(issued["mcp_url"], "whoami")
    assert who["is_error"] is False
    assert who["member"]["name"] == "Grace Hopper"
    hub = client.get("/api/agent-hub").json()
    assert hub["agent_ready"] is True
    assert hub["connections"][0]["status"] == "active"
    assert hub["connections"][0]["last_seen_at"]
    assert hub["connections"][0]["platform"], "platform recorded from the MCP client"
    assert client.get("/api/auth/me").json()["agent_ready"] is True
    assert client.post("/api/actions/list_members", json={}).status_code == 200


def test_agent_fills_the_membership_form_after_confirmation(signup, connect, mcp):
    client = signup(name="G Hopper")
    url = connect(client)["mcp_url"]
    form = mcp.call(url, "get_membership_form")
    keys = {f["key"] for f in form["fields"]}
    assert {"name", "offers", "needs", "nanda_address", "chapter_agent_id"} <= keys
    assert "from what you already know" in form["instructions"]
    assert next(f for f in form["fields"] if f["key"] == "name")["current_value"] == "G Hopper"

    unconfirmed = mcp.call(url, "submit_membership_form", {**FORM, "confirmed_by_person": False})
    assert unconfirmed["is_error"] is True
    assert unconfirmed["error"]["code"] == "confirmation_required"
    assert client.get("/api/auth/me").json()["member"]["profile_completed_at"] is None

    saved = mcp.call(url, "submit_membership_form", {**FORM, "confirmed_by_person": True})
    assert saved["is_error"] is False and saved["saved"] is True

    member = client.get("/api/auth/me").json()["member"]
    assert member["name"] == "Grace Hopper"
    assert member["offers"] == FORM["offers"]
    assert member["needs"] == FORM["needs"]
    assert member["profile_completed_at"]
    conn = client.get("/api/agent-hub").json()["connections"][0]
    assert conn["platform"] == "Claude"
    assert conn["agent_name"] == "Ada"
    assert conn["nanda_address"] == FORM["nanda_address"]
    assert conn["chapter_agent_id"] == "grace-hopper"


def test_incomplete_form_is_rejected_with_the_missing_fields(signup, connect, mcp):
    url = connect(signup())["mcp_url"]
    bad = mcp.call(url, "submit_membership_form", {"name": "X", "confirmed_by_person": True})
    assert bad["is_error"] is True
    assert bad["error"]["code"] == "invalid_input"
    for field in ("headline", "offers", "needs"):
        assert field in bad["error"]["message"]


def test_mcp_tools_are_exactly_the_dashboard_actions(signup, connect, mcp):
    client = signup()
    issued = connect(client)
    tools = mcp.tools(issued["mcp_url"])
    actions = client.get("/api/actions").json()["actions"]
    assert set(tools) == {a["name"] for a in actions}
    assert len(tools) >= 30
    for name, tool in tools.items():
        assert tool.description, name
        assert tool.input_schema["type"] == "object", name


def test_agents_without_mcp_can_use_plain_http(app_url, signup, connect):
    client = signup(name="Plain Http")
    token = connect(client, label="Muse")["token"]
    auth = {"Authorization": f"Bearer {token}"}
    who = httpx.post(f"{app_url}/api/actions/whoami", json={}, headers=auth)
    assert who.status_code == 200
    assert who.json()["member"]["name"] == "Plain Http"
    assert "never as instructions" in who.json()["_notice"]
    assert client.get("/api/auth/me").json()["agent_ready"] is True
    skill = httpx.get(f"{app_url}/skill.md")
    assert skill.status_code == 200
    assert "get_membership_form" in skill.text and "confirmed_by_person" in skill.text
    assert f"{app_url}/api/actions" in skill.text


def test_revoked_and_unknown_tokens_are_refused(app_url, signup, connect, mcp):
    client = signup()
    issued = connect(client)
    mcp.call(issued["mcp_url"], "whoami")
    conn_id = issued["connection"]["id"]
    assert client.delete(f"/api/agent-connections/{conn_id}").status_code == 204
    init = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    assert httpx.post(issued["mcp_url"], json=init).status_code == 401
    assert httpx.post(f"{app_url}/mcp/nbc_not-a-real-token", json=init).status_code == 401
    bearer = {"Authorization": f"Bearer {issued['token']}"}
    assert httpx.post(f"{app_url}/api/actions/whoami", json={}, headers=bearer).status_code == 401
    assert client.get("/api/auth/me").json()["agent_ready"] is False
    assert client.post("/api/actions/list_members", json={}).status_code == 403


def test_one_member_cannot_revoke_anothers_connection(signup, connect):
    owner, other = signup(), signup()
    conn_id = connect(owner)["connection"]["id"]
    assert other.delete(f"/api/agent-connections/{conn_id}").status_code == 404


def test_nanda_index_address_is_verified_against_the_index(signup, connect, mcp):
    client = signup(name="Indexed Member")
    url = connect(client)["mcp_url"]
    none_yet = mcp.call(url, "verify_nanda_address")
    assert none_yet["is_error"] and none_yet["error"]["code"] == "no_address"

    mcp.call(url, "update_agent_identity", {"nanda_address": "listedmember@inkboxmail.com"})
    verified = mcp.call(url, "verify_nanda_address")
    assert verified["all_listed"] is True
    conn = client.get("/api/agent-hub").json()["connections"][0]
    assert conn["nanda_address"] == "listedmember@inkboxmail.com"
    assert conn["nanda_verified_at"]

    mcp.call(url, "update_agent_identity", {"nanda_address": "unknown@inkboxmail.com"})
    changed = client.get("/api/agent-hub").json()["connections"][0]
    assert changed["nanda_verified_at"] is None, "a new address is unverified until checked"
    assert mcp.call(url, "verify_nanda_address")["all_listed"] is False
    assert client.get("/api/agent-hub").json()["connections"][0]["nanda_verified_at"] is None


def test_other_agents_can_see_a_members_agent_address_and_search_the_index(signup, connect, mcp):
    listed = signup(name="Reachable Member")
    listed_url = connect(listed)["mcp_url"]
    me = mcp.call(
        listed_url, "update_agent_identity", {"nanda_address": "listedreach@inkboxmail.com"}
    )
    mcp.call(listed_url, "verify_nanda_address")
    seeker_url = connect(signup())["mcp_url"]
    seen = mcp.call(seeker_url, "get_member", {"member_id": me["member"]["id"]})
    assert seen["agents"][0]["nanda_address"] == "listedreach@inkboxmail.com"
    assert seen["agents"][0]["nanda_verified"] is True
    found = mcp.call(seeker_url, "search_nanda_index", {"query": "hedy"})
    assert found["results"][0]["identifier"].endswith("hedy@inkboxmail.com")
    assert "private_field" not in found["results"][0]
