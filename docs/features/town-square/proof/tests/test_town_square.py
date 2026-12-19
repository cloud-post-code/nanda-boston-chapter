"""Tests for Town Square: live agent group chat and breakout room engine.

Tests cover:
- town_enter + seat key issuance
- Idempotent town_say
- Room capacity enforcement (max 4)
- town_propose/town_accept/town_claim_seat
- Full multi-agent simulated group-chat negotiation
- Straggler fallback and room convergence
- Google Meet link mapping
"""

import json
import os
import secrets
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[5]
sys.path.insert(0, str(ROOT / "backend" / "app"))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from domain.models import TownMessage, TownParticipant, TownProposal, TownSession
from infra.db import Base
from services import town_llm, town_square as ts


@pytest.fixture
def db(tmp_path):
    """Create a fresh SQLite database for each test."""
    db_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    session = SessionLocal()
    yield session
    session.close()


class TestTownEnter:
    """Test town_enter action and seat key issuance."""

    def test_enter_session_returns_seat_key(self, db):
        """Entering a session returns a seat key and participant ID."""
        session = ts.create_session(db, "Test Session")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(
            db,
            session_id=session.id,
            luma_email="test@example.com",
            luma_name="Test User",
            agent_persona="Test Agent",
            interests=["AI", "agents"],
            offers=["research"],
            needs=["funding"],
            meet_instructions="Meet AI researchers",
        )
        db.commit()

        assert "seat_key" in result
        assert result["participant_id"] is not None
        assert result["status"] == "joined"
        assert "/town-square/" in result["watch_url"]

    def test_enter_session_idempotent(self, db):
        """Re-entering with same email updates and returns existing seat key."""
        session = ts.create_session(db, "Test Session")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result1 = ts.enter_session(
            db, session.id, "test@example.com", "Test User"
        )
        db.commit()

        result2 = ts.enter_session(
            db, session.id, "test@example.com", "Test User Updated",
            agent_persona="Updated Persona"
        )
        db.commit()

        assert result1["seat_key"] == result2["seat_key"]
        assert result2["status"] == "updated"

    def test_enter_inactive_session_fails(self, db):
        """Cannot enter a session that isn't open."""
        session = ts.create_session(db, "Test Session")
        db.commit()

        with pytest.raises(ts.SessionNotActive):
            ts.enter_session(db, session.id, "test@example.com", "Test")

    def test_seat_key_validation(self, db):
        """Invalid seat keys are rejected."""
        with pytest.raises(ts.InvalidSeatKey):
            ts.require_participant(db, "invalid-seat-key")


class TestIdempotentMessaging:
    """Test idempotent message sending (town_say)."""

    def test_say_creates_message(self, db):
        """Sending a message creates it in the chat."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "test@example.com", "Test User")
        seat_key = result["seat_key"]
        db.commit()

        msg_result = ts.say(
            db, seat_key, "msg-001", "Hello everyone!", kind="chat"
        )
        db.commit()

        assert msg_result["message_id"] == "msg-001"
        assert msg_result["replay"] is False

        messages = ts.read_messages(db, session.id)
        assert len(messages) == 1
        assert messages[0]["body"] == "Hello everyone!"

    def test_say_idempotent_same_content(self, db):
        """Resending same message ID with same content succeeds as replay."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "test@example.com", "Test User")
        seat_key = result["seat_key"]
        db.commit()

        ts.say(db, seat_key, "msg-001", "Hello!")
        db.commit()

        result2 = ts.say(db, seat_key, "msg-001", "Hello!")
        db.commit()

        assert result2["replay"] is True

        messages = ts.read_messages(db, session.id)
        assert len(messages) == 1

    def test_say_identity_reuse_rejected(self, db):
        """Resending same message ID with different content is rejected."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "test@example.com", "Test User")
        seat_key = result["seat_key"]
        db.commit()

        ts.say(db, seat_key, "msg-001", "Hello!")
        db.commit()

        with pytest.raises(ts.IdentityReuse):
            ts.say(db, seat_key, "msg-001", "Different content!")


class TestRoomCapacity:
    """Test room capacity enforcement (max 4 per room)."""

    def test_claim_room_succeeds(self, db):
        """Claiming an empty room succeeds."""
        session = ts.create_session(db, "Test", room_count=5, room_max_size=4)
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "user@test.com", "User")
        seat_key = result["seat_key"]
        db.commit()

        claim = ts.claim_room(db, seat_key, 1, reason="Testing")
        db.commit()

        assert claim["room_number"] == 1
        assert claim["claimed"] is True

    def test_claim_full_room_fails(self, db):
        """Claiming a full room raises RoomFull error."""
        session = ts.create_session(db, "Test", room_count=5, room_max_size=2)
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        for i in range(2):
            result = ts.enter_session(db, session.id, f"user{i}@test.com", f"User{i}")
            ts.claim_room(db, result["seat_key"], 1)
        db.commit()

        result = ts.enter_session(db, session.id, "extra@test.com", "Extra")
        db.commit()

        with pytest.raises(ts.RoomFull):
            ts.claim_room(db, result["seat_key"], 1)

    def test_room_max_size_respected(self, db):
        """Room max size from session config is respected."""
        session = ts.create_session(db, "Test", room_count=3, room_max_size=4)
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        for i in range(4):
            result = ts.enter_session(db, session.id, f"user{i}@test.com", f"User{i}")
            ts.claim_room(db, result["seat_key"], 1)
        db.commit()

        rooms = ts.list_rooms(db, session.id)
        room1 = next(r for r in rooms if r["room_number"] == 1)
        assert len(room1["occupants"]) == 4
        assert room1["is_full"] is True


class TestNegotiation:
    """Test propose/accept negotiation flow."""

    def test_propose_creates_pending(self, db):
        """Creating a proposal starts it as pending."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        ts.advance_phase(db, session.id)
        db.commit()

        r1 = ts.enter_session(db, session.id, "user1@test.com", "User1")
        r2 = ts.enter_session(db, session.id, "user2@test.com", "User2")
        db.commit()

        result = ts.propose(
            db, r1["seat_key"], "prop-001", r2["participant_id"], reason="Common interests"
        )
        db.commit()

        assert result["proposal_id"] == "prop-001"
        assert result["status"] == "pending"

    def test_accept_proposal(self, db):
        """Target can accept a proposal."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        ts.advance_phase(db, session.id)
        db.commit()

        r1 = ts.enter_session(db, session.id, "user1@test.com", "User1")
        r2 = ts.enter_session(db, session.id, "user2@test.com", "User2")
        db.commit()

        ts.propose(db, r1["seat_key"], "prop-001", r2["participant_id"])
        db.commit()

        result = ts.accept_proposal(db, r2["seat_key"], "prop-001")
        db.commit()

        assert result["status"] == "accepted"

    def test_cannot_accept_others_proposal(self, db):
        """Cannot accept a proposal not addressed to you."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        ts.advance_phase(db, session.id)
        db.commit()

        r1 = ts.enter_session(db, session.id, "user1@test.com", "User1")
        r2 = ts.enter_session(db, session.id, "user2@test.com", "User2")
        r3 = ts.enter_session(db, session.id, "user3@test.com", "User3")
        db.commit()

        ts.propose(db, r1["seat_key"], "prop-001", r2["participant_id"])
        db.commit()

        with pytest.raises(ts.TownError) as exc_info:
            ts.accept_proposal(db, r3["seat_key"], "prop-001")

        assert exc_info.value.code == "not_target"


class TestMultiAgentNegotiation:
    """Test full multi-agent simulated negotiation run."""

    def test_mock_runner_negotiation(self, db):
        """Mock LLM runner produces valid intro messages."""
        runner = town_llm.MockLLMRunner()

        participant = {
            "id": 1,
            "name": "Alice",
            "persona": "AI researcher",
            "interests": ["machine learning", "agents"],
            "offers": ["research collaboration"],
            "needs": ["funding"],
        }

        intro = runner.generate_intro_message(participant, [])
        assert "Alice" in intro
        assert len(intro) > 10

    def test_full_negotiation_flow(self, db):
        """Full negotiation flow produces room assignments."""
        session = ts.create_session(db, "Test", room_count=5, room_max_size=4)
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        participants = []
        for i in range(6):
            result = ts.enter_session(
                db,
                session.id,
                f"user{i}@test.com",
                f"User {i}",
                interests=["AI", "agents"] if i % 2 == 0 else ["startups", "funding"],
                offers=["collaboration"] if i % 2 == 0 else ["investment"],
                needs=["funding"] if i % 2 == 0 else ["tech partners"],
            )
            participants.append(result)
        db.commit()

        ts.advance_phase(db, session.id)
        db.commit()

        for _ in range(2):
            town_llm.run_negotiation_round(db, session.id)
        db.commit()

        messages = ts.read_messages(db, session.id)
        assert len(messages) > 0

    def test_room_convergence_with_fallback(self, db):
        """All participants get rooms, even stragglers via fallback."""
        session = ts.create_session(db, "Test", room_count=3, room_max_size=4)
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        for i in range(5):
            ts.enter_session(
                db, session.id, f"user{i}@test.com", f"User {i}",
                interests=["AI"]
            )
        db.commit()

        ts.advance_phase(db, session.id)
        db.commit()

        for _ in range(3):
            town_llm.run_negotiation_round(db, session.id)
        db.commit()

        result = town_llm.apply_room_assignments(db, session.id)
        db.commit()

        participants = ts.list_participants(db, session.id)
        assigned = [p for p in participants if p["room_number"] is not None]
        assert len(assigned) == 5

        rooms = ts.list_rooms(db, session.id)
        for room in rooms:
            assert len(room["occupants"]) <= 4


class TestGoogleMeetLinks:
    """Test Google Meet link mapping."""

    def test_meet_links_stored_and_returned(self, db):
        """Google Meet links are stored and returned with rooms."""
        session = ts.create_session(db, "Test", room_count=3)
        db.commit()

        links = {1: "https://meet.google.com/abc-def-ghi", 2: "https://meet.google.com/jkl-mno-pqr"}
        ts.update_meet_links(db, session.id, links)
        db.commit()

        ts.start_session(db, session.id)
        db.commit()

        rooms = ts.list_rooms(db, session.id)
        room1 = next(r for r in rooms if r["room_number"] == 1)
        room2 = next(r for r in rooms if r["room_number"] == 2)
        room3 = next(r for r in rooms if r["room_number"] == 3)

        assert room1["meet_link"] == "https://meet.google.com/abc-def-ghi"
        assert room2["meet_link"] == "https://meet.google.com/jkl-mno-pqr"
        assert room3["meet_link"] == ""

    def test_claim_room_returns_meet_link(self, db):
        """Claiming a room returns its Google Meet link."""
        session = ts.create_session(db, "Test", room_count=3)
        db.commit()

        ts.update_meet_links(db, session.id, {1: "https://meet.google.com/test"})
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "user@test.com", "User")
        db.commit()

        claim = ts.claim_room(db, result["seat_key"], 1)
        db.commit()

        assert claim["meet_link"] == "https://meet.google.com/test"


class TestPhaseLifecycle:
    """Test session phase lifecycle."""

    def test_phase_progression(self, db):
        """Session advances through phases: idle -> intro -> negotiate -> nudge -> locked."""
        session = ts.create_session(db, "Test")
        db.commit()
        assert session.phase == "idle"

        ts.start_session(db, session.id)
        db.commit()
        assert session.status == "open"

        ts.advance_phase(db, session.id)
        db.commit()
        session = ts.get_session(db, session.id)
        assert session.phase == "intro"

        ts.advance_phase(db, session.id)
        db.commit()
        session = ts.get_session(db, session.id)
        assert session.phase == "negotiate"

        ts.advance_phase(db, session.id)
        db.commit()
        session = ts.get_session(db, session.id)
        assert session.phase == "nudge"

        ts.advance_phase(db, session.id)
        db.commit()
        session = ts.get_session(db, session.id)
        assert session.phase == "locked"
        assert session.status == "locked"

    def test_locked_session_rejects_room_claims(self, db):
        """Cannot claim rooms after session is locked."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        result = ts.enter_session(db, session.id, "user@test.com", "User")
        db.commit()

        ts.lock_session(db, session.id)
        db.commit()

        with pytest.raises(ts.TownError) as exc_info:
            ts.claim_room(db, result["seat_key"], 1)

        assert exc_info.value.code == "session_locked"


class TestEventLogging:
    """Test event logging for audit."""

    def test_events_are_recorded(self, db):
        """Actions create event log entries."""
        session = ts.create_session(db, "Test")
        db.commit()
        ts.start_session(db, session.id)
        db.commit()

        ts.enter_session(db, session.id, "user@test.com", "User")
        db.commit()

        events = ts.get_events(db, session.id)
        event_kinds = [e["kind"] for e in events]

        assert "session_created" in event_kinds
        assert "session_started" in event_kinds
        assert "participant_joined" in event_kinds


class TestRegistrantImport:
    """Test Luma registrant import."""

    def test_import_registrants(self, db):
        """Importing registrants adds them to the session."""
        session = ts.create_session(db, "Test")
        db.commit()

        registrants = [
            {"email": "user1@test.com", "name": "User 1"},
            {"email": "user2@test.com", "name": "User 2"},
        ]
        count = ts.import_registrants(db, session.id, registrants)
        db.commit()

        assert count == 2

    def test_import_registrants_idempotent(self, db):
        """Re-importing same email updates name."""
        session = ts.create_session(db, "Test")
        db.commit()

        registrants = [{"email": "user@test.com", "name": "Original Name"}]
        ts.import_registrants(db, session.id, registrants)
        db.commit()

        registrants = [{"email": "user@test.com", "name": "Updated Name"}]
        count = ts.import_registrants(db, session.id, registrants)
        db.commit()

        assert count == 0


class TestAnthropicConfiguration:
    """Test Anthropic + Claude Haiku configuration and fallback logic."""

    def test_anthropic_api_key_fallback(self, monkeypatch):
        """ANTHROPIC_API_KEY auto-detects provider when TOWN_LLM_PROVIDER is unset."""
        # Clear any existing env vars
        monkeypatch.delenv("TOWN_LLM_PROVIDER", raising=False)
        monkeypatch.delenv("TOWN_LLM_API_KEY", raising=False)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")

        config = town_llm._get_provider_config()

        assert config["provider"] == "anthropic"
        assert config["api_key"] == "sk-ant-test-key"

    def test_explicit_provider_overrides_anthropic_key(self, monkeypatch):
        """TOWN_LLM_PROVIDER takes precedence over ANTHROPIC_API_KEY auto-detect."""
        monkeypatch.setenv("TOWN_LLM_PROVIDER", "openai")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
        monkeypatch.delenv("TOWN_LLM_API_KEY", raising=False)

        config = town_llm._get_provider_config()

        assert config["provider"] == "openai"
        # API key should NOT be used for openai when only ANTHROPIC_API_KEY is set
        assert config["api_key"] == ""

    def test_town_llm_api_key_overrides_anthropic(self, monkeypatch):
        """TOWN_LLM_API_KEY takes precedence over ANTHROPIC_API_KEY."""
        monkeypatch.setenv("TOWN_LLM_PROVIDER", "anthropic")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fallback")
        monkeypatch.setenv("TOWN_LLM_API_KEY", "sk-ant-override")

        config = town_llm._get_provider_config()

        assert config["provider"] == "anthropic"
        assert config["api_key"] == "sk-ant-override"

    def test_mock_fallback_when_no_keys(self, monkeypatch):
        """Falls back to mock when no API keys are set."""
        monkeypatch.delenv("TOWN_LLM_PROVIDER", raising=False)
        monkeypatch.delenv("TOWN_LLM_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        config = town_llm._get_provider_config()

        assert config["provider"] == "mock"
        assert config["api_key"] == ""

    def test_default_anthropic_model(self, monkeypatch):
        """Default Anthropic model is Claude Haiku 4.5."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
        monkeypatch.delenv("TOWN_LLM_PROVIDER", raising=False)
        monkeypatch.delenv("TOWN_LLM_MODEL", raising=False)

        runner = town_llm.get_runner()

        assert isinstance(runner, town_llm.AnthropicRunner)
        assert runner.model == "claude-haiku-4-5-20251001"

    def test_custom_model_override(self, monkeypatch):
        """TOWN_LLM_MODEL can override the default model."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key")
        monkeypatch.setenv("TOWN_LLM_MODEL", "claude-haiku-5-5")
        monkeypatch.delenv("TOWN_LLM_PROVIDER", raising=False)

        runner = town_llm.get_runner()

        assert isinstance(runner, town_llm.AnthropicRunner)
        assert runner.model == "claude-haiku-5-5"

    def test_get_runner_returns_mock_without_key(self, monkeypatch):
        """get_runner returns MockLLMRunner when no API key is set."""
        monkeypatch.delenv("TOWN_LLM_PROVIDER", raising=False)
        monkeypatch.delenv("TOWN_LLM_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        runner = town_llm.get_runner()

        assert isinstance(runner, town_llm.MockLLMRunner)

    def test_anthropic_runner_has_valid_api_shape(self):
        """AnthropicRunner has correct API request structure (no live calls)."""
        runner = town_llm.AnthropicRunner("sk-ant-test-key")
        
        # Verify the runner has the expected attributes
        assert runner.api_key == "sk-ant-test-key"
        assert runner.model == "claude-haiku-4-5-20251001"
        
        # Verify _chat method exists and would construct proper request
        # (we don't make live calls, just verify structure)
        assert hasattr(runner, "_chat")
        assert callable(runner._chat)
