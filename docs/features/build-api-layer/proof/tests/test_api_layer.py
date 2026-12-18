"""Black-box proof: the API runs, and people can sign up, sign in and sign out."""

import httpx


def test_health_reports_ok(app_url):
    body = httpx.get(f"{app_url}/health").json()
    assert body == {"status": "ok", "chapter": "boston"}


def test_sign_up_starts_a_session(signup):
    client = signup(name="Ada Lovelace")
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    data = me.json()
    assert data["member"]["name"] == "Ada Lovelace"
    assert data["member"]["email"] == client.headers["x-test-email"]
    assert data["member"]["role"] == "member"
    assert data["agent_ready"] is False
    assert "password" not in str(data).lower()


def test_session_cookie_is_http_only(app_url):
    body = {"email": "cookie-check@example.com", "password": "long enough pw", "name": "C"}
    resp = httpx.post(f"{app_url}/api/auth/sign-up", json=body)
    cookie = resp.headers["set-cookie"].lower()
    assert "nanda_session=" in cookie
    assert "httponly" in cookie
    assert "samesite=lax" in cookie


def test_duplicate_email_is_refused(app_url, signup):
    client = signup()
    body = {
        "email": client.headers["x-test-email"].upper(),
        "password": "another pw 123",
        "name": "X",
    }
    resp = httpx.post(f"{app_url}/api/auth/sign-up", json=body)
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "email_taken"


def test_weak_password_and_bad_email_are_rejected(app_url):
    short = {"email": "a@example.com", "password": "short", "name": "A"}
    assert httpx.post(f"{app_url}/api/auth/sign-up", json=short).status_code == 422
    bad = {"email": "not-an-email", "password": "long enough pw", "name": "A"}
    assert httpx.post(f"{app_url}/api/auth/sign-up", json=bad).status_code == 422


def test_sign_in_with_right_and_wrong_password(app_url, signup):
    email = signup().headers["x-test-email"]
    wrong = httpx.post(
        f"{app_url}/api/auth/sign-in", json={"email": email, "password": "nope nope"}
    )
    assert wrong.status_code == 401
    assert wrong.json()["detail"]["code"] == "invalid_credentials"
    with httpx.Client(base_url=app_url) as fresh:
        ok = fresh.post(
            "/api/auth/sign-in", json={"email": email, "password": "correct horse battery"}
        )
        assert ok.status_code == 200
        assert fresh.get("/api/auth/me").json()["member"]["email"] == email


def test_sign_out_ends_the_session(app_url, signup):
    client = signup()
    token = client.cookies["nanda_session"]
    assert client.post("/api/auth/sign-out").status_code == 204
    replay = httpx.get(f"{app_url}/api/auth/me", cookies={"nanda_session": token})
    assert replay.status_code == 401
    assert replay.json()["detail"]["code"] == "not_signed_in"


def test_anonymous_calls_are_refused(app_url):
    assert httpx.get(f"{app_url}/api/auth/me").status_code == 401
    assert httpx.get(f"{app_url}/api/actions").status_code == 401
    assert httpx.post(f"{app_url}/api/actions/list_members", json={}).status_code == 401
    assert httpx.get(f"{app_url}/api/agent-hub").status_code == 401
