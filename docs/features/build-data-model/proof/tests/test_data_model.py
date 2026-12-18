"""Migration proof: Alembic builds the full schema, with no drift from the models,
and the app runs on a migrated database without creating tables itself.

Runs on SQLite always, and on Postgres too when PROOF_POSTGRES_URL is set.
"""

import os
import subprocess
import sys
from pathlib import Path

import httpx
import pytest
from sqlalchemy import create_engine, inspect

BACKEND = Path(__file__).parents[5] / "backend"
EXPECTED_TABLES = {
    "members",
    "member_sessions",
    "agent_connections",
    "startups",
    "events",
    "event_rsvps",
    "community_groups",
    "group_memberships",
    "member_connections",
    "messages",
    "polls",
    "poll_votes",
    "invites",
}


def _alembic(url: str, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "DATABASE_URL": url}
    cmd = [sys.executable, "-m", "alembic", *args]
    return subprocess.run(cmd, cwd=BACKEND, env=env, capture_output=True, text=True)


def _engine_url(url: str) -> str:
    return url.replace("postgresql://", "postgresql+psycopg://", 1)


@pytest.fixture(params=["sqlite", "postgres"])
def database_url(request: pytest.FixtureRequest, tmp_path: Path) -> str:
    if request.param == "sqlite":
        return f"sqlite:///{tmp_path / 'migrated.db'}"
    url = os.environ.get("PROOF_POSTGRES_URL")
    if not url:
        pytest.skip("PROOF_POSTGRES_URL not set")
    return url


def test_migrations_build_the_schema_and_match_the_models(database_url):
    up = _alembic(database_url, "upgrade", "head")
    assert up.returncode == 0, up.stderr
    tables = set(inspect(create_engine(_engine_url(database_url))).get_table_names())
    assert EXPECTED_TABLES <= tables
    drift = _alembic(database_url, "check")
    assert drift.returncode == 0, drift.stdout + drift.stderr


def test_app_runs_on_a_migrated_database(database_url, request, launch_app):
    assert _alembic(database_url, "upgrade", "head").returncode == 0
    proc, url = launch_app({"DATABASE_URL": database_url, "AUTO_CREATE_SCHEMA": "false"})
    try:
        email = f"migrated-{os.getpid()}-{request.node.callspec.id}@example.com"
        body = {"email": email, "password": "long enough pw", "name": "Mig Rated"}
        with httpx.Client(base_url=url) as client:
            assert client.post("/api/auth/sign-up", json=body).status_code == 201
            assert client.get("/api/auth/me").json()["member"]["email"] == email
    finally:
        proc.terminate()
        proc.wait(timeout=10)
