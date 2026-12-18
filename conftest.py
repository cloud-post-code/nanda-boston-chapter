"""Shared proof fixtures: a real app process on a throwaway database, driven over HTTP."""

import asyncio
import json
import os
import socket
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from playwright.sync_api import Browser, Page, sync_playwright

ROOT = Path(__file__).parent
APP_DIR = ROOT / "backend" / "app"
DIST_DIR = ROOT / "frontend" / "app" / "dist"
SITE_DIR = ROOT / "site"


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def wait_for(url: str, seconds: float = 30) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if httpx.get(url, timeout=1).status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.2)
    raise RuntimeError(f"{url} did not come up")


def start_app(env: dict[str, str]) -> tuple[subprocess.Popen[bytes], str]:
    """Start the API with uvicorn on a free port; returns the process and its base URL."""
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    full_env = {**os.environ, "APP_URL": url, "RATE_AUTH_PER_MIN": "100000", **env}
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "main:app",
        "--port",
        str(port),
        "--log-level",
        "warning",
    ]
    proc = subprocess.Popen(cmd, cwd=APP_DIR, env=full_env)
    try:
        wait_for(f"{url}/health")
    except RuntimeError:
        proc.terminate()
        raise
    return proc, url


class _FakeIndex(BaseHTTPRequestHandler):
    """Stand-in for api.nandaindex.org: addresses starting with "listed" are active."""

    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/api/v1/resolve":
            locator = query.get("locator", [""])[0]
            address = locator.removeprefix("urn:air:host39.org:personal:")
            if not address.startswith("listed"):
                return self._send(404, {"error": "not_found"})
            extensions = {"org.projectnanda": {"status": "active", "emailVerified": True}}
            return self._send(200, {"entry": {"identifier": locator, "extensions": extensions}})
        if url.path == "/api/v1/search":
            name = query.get("q", [""])[0]
            row = {
                "identifier": f"urn:air:host39.org:personal:{name}@inkboxmail.com",
                "display_name": name.title(),
                "status": "active",
                "registry_url": "https://example.org/card.json",
                "private_field": "must not be passed on",
            }
            return self._send(200, {"query": name, "count": 1, "results": [row]})
        return self._send(404, {"error": "not_found"})

    def _send(self, status: int, body: dict[str, Any]) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args: Any) -> None:
        pass


@pytest.fixture(scope="session")
def fake_index_url() -> Iterator[str]:
    """A local double for the NANDA Index, the one external provider the app calls."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeIndex)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="session")
def launch_app() -> Callable[[dict[str, str]], tuple[subprocess.Popen[bytes], str]]:
    return start_app


@pytest.fixture(scope="session")
def static_origin() -> str:
    """Where the static site will be served; chosen first so the app can allow it."""
    return f"http://127.0.0.1:{free_port()}"


@pytest.fixture(scope="session")
def app_url(
    tmp_path_factory: pytest.TempPathFactory, fake_index_url: str, static_origin: str
) -> Iterator[str]:
    db = tmp_path_factory.mktemp("db") / "proof.db"
    env = {
        "DATABASE_URL": f"sqlite:///{db}",
        "AUTO_CREATE_SCHEMA": "true",
        "NANDA_INDEX_API_URL": fake_index_url,
        "SITE_DIR": str(SITE_DIR),
        "ADMIN_EMAILS": "organiser@example.com",
        "JOIN_ORIGINS": static_origin,
    }
    if (DIST_DIR / "index.html").is_file():
        env["FRONTEND_DIST"] = str(DIST_DIR)
    proc, url = start_app(env)
    yield url
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture
def signup(app_url: str) -> Iterator[Callable[..., httpx.Client]]:
    """Create a member and return a signed-in HTTP client (cookie jar) for them."""
    clients: list[httpx.Client] = []

    def make(name: str = "Test Member", **extra: str) -> httpx.Client:
        client = httpx.Client(base_url=app_url, timeout=10)
        email = f"{uuid.uuid4().hex[:12]}@example.com"
        body = {"email": email, "password": "correct horse battery", "name": name, **extra}
        resp = client.post("/api/auth/sign-up", json=body)
        assert resp.status_code == 201, resp.text
        client.headers["x-test-email"] = email
        clients.append(client)
        return client

    yield make
    for client in clients:
        client.close()


@pytest.fixture
def connect() -> Callable[[httpx.Client], dict[str, Any]]:
    """Issue an agent connection for a signed-in member; returns token and URLs."""

    def make(client: httpx.Client, label: str = "Claude") -> dict[str, Any]:
        resp = client.post("/api/agent-connections", json={"label": label})
        assert resp.status_code == 201, resp.text
        data: dict[str, Any] = resp.json()
        return data

    return make


@pytest.fixture(scope="session")
def organiser(app_url: str) -> Iterator[tuple[httpx.Client, str]]:
    """The chapter organiser (admin): a signed-in client and their agent's MCP address."""
    client = httpx.Client(base_url=app_url, timeout=10)
    body = {"email": "organiser@example.com", "password": "correct horse battery"}
    if (
        client.post("/api/auth/sign-up", json={**body, "name": "Olive Organiser"}).status_code
        == 409
    ):
        assert client.post("/api/auth/sign-in", json=body).status_code == 200
    made = client.post("/api/agent-connections", json={"label": "Claude"}).json()
    bearer = {"authorization": f"Bearer {made['token']}"}
    assert client.post("/api/actions/whoami", json={}, headers=bearer).status_code == 200
    yield client, made["mcp_url"]
    client.close()


class Mcp:
    """Drives the chapter's MCP endpoint with the official MCP client SDK."""

    @staticmethod
    async def _run(url: str, fn: Callable[[ClientSession], Any]) -> Any:
        async with streamable_http_client(url) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                return await fn(session)

    def _sync(self, url: str, fn: Callable[[ClientSession], Any]) -> Any:
        """Run in a worker thread: the browser driver owns the main thread's event loop."""
        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(lambda: asyncio.run(self._run(url, fn))).result()

    def tools(self, url: str) -> dict[str, Any]:
        async def go(session: ClientSession) -> dict[str, Any]:
            listed = await session.list_tools()
            return {t.name: t for t in listed.tools}

        result: dict[str, Any] = self._sync(url, go)
        return result

    def call(self, url: str, name: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
        """Call a tool; returns its JSON payload, with `is_error` added."""

        async def go(session: ClientSession) -> dict[str, Any]:
            res = await session.call_tool(name, args or {})
            payload: dict[str, Any] = json.loads(res.content[0].text)  # type: ignore[union-attr]
            payload["is_error"] = bool(res.is_error)
            return payload

        result: dict[str, Any] = self._sync(url, go)
        return result


@pytest.fixture
def mcp() -> Mcp:
    return Mcp()


@pytest.fixture(scope="session")
def dashboard_url(app_url: str) -> str:
    """The app serving the built dashboard. Build it first; the proof does not."""
    if not (DIST_DIR / "index.html").is_file():
        pytest.fail("Dashboard not built. Run: cd frontend/app && pnpm install && pnpm build")
    return app_url


@pytest.fixture(scope="session")
def site_url(app_url: str) -> str:
    """The landing page: the same app, at its root."""
    return app_url


@pytest.fixture(scope="session")
def static_site_url(
    tmp_path_factory: pytest.TempPathFactory, app_url: str, static_origin: str
) -> Iterator[str]:
    """The static site, built by the real script and served on its own origin."""
    out = tmp_path_factory.mktemp("static-site")
    build = [sys.executable, str(ROOT / "scripts" / "build_static_site.py")]
    subprocess.run([*build, "--api-url", app_url, "--out", str(out)], check=True)
    port = static_origin.rsplit(":", 1)[1]
    cmd = [sys.executable, "-m", "http.server", port, "--bind", "127.0.0.1"]
    proc = subprocess.Popen(cmd, cwd=out, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wait_for(f"{static_origin}/index.html")
    yield static_origin
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as pw:
        chromium = pw.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    tab = context.new_page()
    tab.set_default_timeout(10_000)
    yield tab
    context.close()
