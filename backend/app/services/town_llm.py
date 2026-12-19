"""Provider-agnostic LLM runner for Town Square agent negotiation.

Supports OpenAI, Anthropic, xAI/Grok via environment variables.
Falls back to deterministic mock/heuristic mode when no API key is set.

Anthropic Configuration:
- Set ANTHROPIC_API_KEY (or TOWN_LLM_API_KEY) with your API key
- If ANTHROPIC_API_KEY is set and TOWN_LLM_PROVIDER is unset, defaults to "anthropic"
- Default model: claude-haiku-4-5-20251001 (Claude Haiku 4.5)
"""

import json
import os
import random
import uuid
from typing import Any

from sqlalchemy.orm import Session

from services import town_square as ts

# Default Anthropic model - Claude Haiku 4.5 (current as of Dec 2026)
# See: https://platform.claude.com/docs/en/models/haiku-4-5/overview
DEFAULT_ANTHROPIC_MODEL = "claude-haiku-4-5-20251001"


def _get_provider_config() -> dict[str, Any]:
    """Get LLM provider configuration from environment.
    
    Priority for API key:
    1. TOWN_LLM_API_KEY (explicit override)
    2. ANTHROPIC_API_KEY (when provider is anthropic or auto-detected)
    
    Provider auto-detection:
    - If TOWN_LLM_PROVIDER is set, use it
    - If ANTHROPIC_API_KEY is set (and TOWN_LLM_PROVIDER is not), default to "anthropic"
    - Otherwise, default to "mock"
    """
    explicit_provider = os.environ.get("TOWN_LLM_PROVIDER", "")
    town_api_key = os.environ.get("TOWN_LLM_API_KEY", "")
    anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    
    # Determine provider
    if explicit_provider:
        provider = explicit_provider
    elif anthropic_api_key:
        # Auto-detect Anthropic when ANTHROPIC_API_KEY is set
        provider = "anthropic"
    else:
        provider = "mock"
    
    # Determine API key (TOWN_LLM_API_KEY takes precedence)
    if town_api_key:
        api_key = town_api_key
    elif provider == "anthropic" and anthropic_api_key:
        api_key = anthropic_api_key
    else:
        api_key = ""
    
    return {
        "provider": provider,
        "api_key": api_key,
        "model": os.environ.get("TOWN_LLM_MODEL", ""),
        "base_url": os.environ.get("TOWN_LLM_BASE_URL", ""),
    }


class MockLLMRunner:
    """Deterministic mock runner for tests and local demos."""

    def generate_intro_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
    ) -> str:
        """Generate an introduction message for a participant."""
        name = participant.get("name", "Anonymous")
        persona = participant.get("persona", "")
        interests = participant.get("interests", [])
        offers = participant.get("offers", [])
        needs = participant.get("needs", [])
        parts = [f"Hi everyone! I'm {name}."]
        if persona:
            parts.append(f"I'm {persona}.")
        if interests:
            parts.append(f"I'm interested in {', '.join(interests[:3])}.")
        if offers:
            parts.append(f"I can help with {', '.join(offers[:2])}.")
        if needs:
            parts.append(f"I'm looking for {', '.join(needs[:2])}.")
        return " ".join(parts)

    def generate_negotiation_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
        messages: list[dict[str, Any]],
        proposals: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Generate a negotiation action: say something, propose, or accept."""
        my_id = participant.get("id")
        pending_for_me = [
            p for p in proposals
            if p.get("target_id") == my_id and p.get("status") == "pending"
        ]
        if pending_for_me:
            return {
                "action": "accept",
                "proposal_id": pending_for_me[0]["proposal_id"],
            }
        already_proposed = {p["target_id"] for p in proposals if p.get("proposer_id") == my_id}
        my_room = participant.get("room_number")
        candidates = [
            p for p in other_participants
            if p.get("id") != my_id
            and p.get("id") not in already_proposed
            and p.get("room_number") is None
        ]
        if candidates and my_room is None:
            target = random.choice(candidates)
            reason = self._match_reason(participant, target)
            return {
                "action": "propose",
                "target_id": target["id"],
                "reason": reason,
            }
        return {
            "action": "say",
            "body": f"Looking forward to meeting everyone!",
        }

    def _match_reason(self, p1: dict[str, Any], p2: dict[str, Any]) -> str:
        """Generate a reason for matching two participants."""
        p1_interests = set(p1.get("interests", []))
        p2_offers = set(p2.get("offers", []))
        p1_needs = set(p1.get("needs", []))
        overlap = p1_interests & p2_offers
        if overlap:
            return f"We both care about {list(overlap)[0]}"
        need_match = p1_needs & p2_offers
        if need_match:
            return f"You can help me with {list(need_match)[0]}"
        return "I think we'd have a great conversation"

    def suggest_room_assignments(
        self,
        participants: list[dict[str, Any]],
        accepted_proposals: list[dict[str, Any]],
        room_count: int,
        room_max_size: int,
    ) -> list[dict[str, Any]]:
        """Suggest room assignments based on accepted proposals."""
        assignments = []
        used_rooms: dict[int, int] = {}
        assigned_ids: set[int] = set()
        for proposal in accepted_proposals:
            proposer_id = proposal.get("proposer_id")
            target_id = proposal.get("target_id")
            if proposer_id in assigned_ids or target_id in assigned_ids:
                continue
            room_num = None
            for r in range(1, room_count + 1):
                current = used_rooms.get(r, 0)
                if current + 2 <= room_max_size:
                    room_num = r
                    break
            if room_num is None:
                for r in range(1, room_count + 1):
                    current = used_rooms.get(r, 0)
                    if current + 1 <= room_max_size:
                        room_num = r
                        break
            if room_num:
                assignments.append({
                    "participant_id": proposer_id,
                    "room_number": room_num,
                    "reason": proposal.get("reason", "Matched via proposal"),
                })
                assignments.append({
                    "participant_id": target_id,
                    "room_number": room_num,
                    "reason": proposal.get("reason", "Matched via proposal"),
                })
                used_rooms[room_num] = used_rooms.get(room_num, 0) + 2
                assigned_ids.add(proposer_id)
                assigned_ids.add(target_id)
        unassigned = [
            p for p in participants
            if p.get("id") not in assigned_ids and p.get("room_number") is None
        ]
        for p in unassigned:
            for r in range(1, room_count + 1):
                current = used_rooms.get(r, 0)
                if 1 <= current < room_max_size:
                    assignments.append({
                        "participant_id": p["id"],
                        "room_number": r,
                        "reason": "Joined open room",
                    })
                    used_rooms[r] = current + 1
                    assigned_ids.add(p["id"])
                    break
        still_unassigned = [
            p for p in participants
            if p.get("id") not in assigned_ids and p.get("room_number") is None
        ]
        for p in still_unassigned:
            for r in range(1, room_count + 1):
                current = used_rooms.get(r, 0)
                if current < room_max_size:
                    assignments.append({
                        "participant_id": p["id"],
                        "room_number": r,
                        "reason": "Auto-assigned by organizer",
                    })
                    used_rooms[r] = current + 1
                    break
        return assignments


class OpenAIRunner:
    """OpenAI-compatible LLM runner."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str = ""):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or "https://api.openai.com/v1"

    def _chat(self, messages: list[dict[str, str]]) -> str:
        import httpx
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "max_tokens": 500,
                "temperature": 0.7,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def generate_intro_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
    ) -> str:
        system = (
            "You are helping an AI agent introduce itself at a networking event. "
            "Write a brief, friendly introduction (2-3 sentences) based on the persona info. "
            "Be conversational and genuine."
        )
        user = f"""Introduce yourself based on:
Name: {participant.get('name', 'Anonymous')}
Persona: {participant.get('persona', '')}
Bio: {participant.get('bio', '')}
Interests: {', '.join(participant.get('interests', []))}
Offers: {', '.join(participant.get('offers', []))}
Needs: {', '.join(participant.get('needs', []))}"""
        return self._chat([{"role": "system", "content": system}, {"role": "user", "content": user}])

    def generate_negotiation_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
        messages: list[dict[str, Any]],
        proposals: list[dict[str, Any]],
    ) -> dict[str, Any]:
        my_id = participant.get("id")
        pending_for_me = [
            p for p in proposals
            if p.get("target_id") == my_id and p.get("status") == "pending"
        ]
        if pending_for_me:
            return {"action": "accept", "proposal_id": pending_for_me[0]["proposal_id"]}
        system = (
            "You are helping an AI agent decide who to meet at a networking event. "
            "Based on the participant's profile and others present, suggest ONE person to meet. "
            "Respond with JSON: {\"target_id\": <id>, \"reason\": \"<brief reason>\"}"
        )
        others_desc = "\n".join([
            f"ID {p['id']}: {p.get('name', '?')} - {p.get('persona', '')}. "
            f"Offers: {', '.join(p.get('offers', []))}. Needs: {', '.join(p.get('needs', []))}"
            for p in other_participants if p.get("id") != my_id and p.get("room_number") is None
        ])
        if not others_desc:
            return {"action": "say", "body": "Looking forward to meeting everyone!"}
        user = f"""My profile:
Name: {participant.get('name', 'Anonymous')}
Interests: {', '.join(participant.get('interests', []))}
Offers: {', '.join(participant.get('offers', []))}
Needs: {', '.join(participant.get('needs', []))}
Who I want to meet: {participant.get('meet_instructions', '')}

Other participants:
{others_desc}

Who should I propose to meet?"""
        try:
            response = self._chat([{"role": "system", "content": system}, {"role": "user", "content": user}])
            data = json.loads(response)
            return {
                "action": "propose",
                "target_id": data.get("target_id"),
                "reason": data.get("reason", ""),
            }
        except (json.JSONDecodeError, KeyError):
            return {"action": "say", "body": "Looking forward to meeting everyone!"}

    def suggest_room_assignments(
        self,
        participants: list[dict[str, Any]],
        accepted_proposals: list[dict[str, Any]],
        room_count: int,
        room_max_size: int,
    ) -> list[dict[str, Any]]:
        return MockLLMRunner().suggest_room_assignments(
            participants, accepted_proposals, room_count, room_max_size
        )


class AnthropicRunner:
    """Anthropic Claude runner.
    
    Uses the Anthropic Messages API with Claude Haiku 4.5 by default.
    API Reference: https://platform.claude.com/docs/en/api/messages/create
    """

    def __init__(self, api_key: str, model: str = ""):
        self.api_key = api_key
        self.model = model or DEFAULT_ANTHROPIC_MODEL

    def _chat(self, system: str, user: str) -> str:
        """Call Anthropic Messages API.
        
        Request shape:
        - Header: x-api-key (required), anthropic-version (required), Content-Type
        - Body: model, max_tokens, system, messages (array of {role, content})
        """
        import httpx
        response = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 500,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()["content"][0]["text"]

    def generate_intro_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
    ) -> str:
        system = (
            "You are helping an AI agent introduce itself at a networking event. "
            "Write a brief, friendly introduction (2-3 sentences)."
        )
        user = f"""Introduce yourself based on:
Name: {participant.get('name', 'Anonymous')}
Persona: {participant.get('persona', '')}
Interests: {', '.join(participant.get('interests', []))}
Offers: {', '.join(participant.get('offers', []))}
Needs: {', '.join(participant.get('needs', []))}"""
        return self._chat(system, user)

    def generate_negotiation_message(
        self,
        participant: dict[str, Any],
        other_participants: list[dict[str, Any]],
        messages: list[dict[str, Any]],
        proposals: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return MockLLMRunner().generate_negotiation_message(
            participant, other_participants, messages, proposals
        )

    def suggest_room_assignments(
        self,
        participants: list[dict[str, Any]],
        accepted_proposals: list[dict[str, Any]],
        room_count: int,
        room_max_size: int,
    ) -> list[dict[str, Any]]:
        return MockLLMRunner().suggest_room_assignments(
            participants, accepted_proposals, room_count, room_max_size
        )


def get_runner(provider: str = "", api_key: str = "", model: str = "", base_url: str = ""):
    """Get the appropriate LLM runner based on configuration.
    
    Provider resolution:
    1. Explicit provider parameter
    2. TOWN_LLM_PROVIDER env var
    3. Auto-detect from ANTHROPIC_API_KEY
    4. Fall back to "mock"
    """
    config = _get_provider_config()
    provider = provider or config["provider"]
    api_key = api_key or config["api_key"]
    model = model or config["model"]
    base_url = base_url or config["base_url"]
    
    if provider == "openai" and api_key:
        return OpenAIRunner(api_key, model or "gpt-4o-mini", base_url)
    elif provider == "anthropic" and api_key:
        return AnthropicRunner(api_key, model or DEFAULT_ANTHROPIC_MODEL)
    elif provider == "xai" and api_key:
        return OpenAIRunner(api_key, model or "grok-2", base_url or "https://api.x.ai/v1")
    
    return MockLLMRunner()


def run_negotiation_round(
    db: Session,
    session_id: int,
    runner=None,
) -> dict[str, Any]:
    """Run one round of server-side agent negotiation."""
    if runner is None:
        runner = get_runner()
    session = ts.get_session(db, session_id)
    if session is None:
        return {"error": "session_not_found"}
    if session.phase not in ("intro", "negotiate"):
        return {"error": f"wrong_phase: {session.phase}"}
    participants = ts.list_participants(db, session_id)
    messages = ts.read_messages(db, session_id)
    proposals = ts.list_proposals(db, session_id)
    actions_taken = []
    for p in participants:
        if not p.get("is_server_driven", True):
            continue
        if p.get("room_number") is not None:
            continue
        if session.phase == "intro":
            msg = runner.generate_intro_message(p, participants)
            msg_id = f"intro-{p['id']}-{uuid.uuid4().hex[:8]}"
            ts.system_say(db, session_id, msg_id, msg, kind="intro", sender_name=p["name"])
            actions_taken.append({"participant_id": p["id"], "action": "intro", "message_id": msg_id})
        elif session.phase == "negotiate":
            action = runner.generate_negotiation_message(p, participants, messages, proposals)
            if action.get("action") == "accept":
                proposal_id = action.get("proposal_id")
                try:
                    participant_obj = db.execute(
                        db.query(ts.TownParticipant).filter_by(id=p["id"])
                    ).scalars().first()
                    if participant_obj:
                        ts.accept_proposal(db, participant_obj.seat_key, proposal_id)
                        actions_taken.append({
                            "participant_id": p["id"],
                            "action": "accept",
                            "proposal_id": proposal_id,
                        })
                except Exception:
                    pass
            elif action.get("action") == "propose":
                target_id = action.get("target_id")
                reason = action.get("reason", "")
                proposal_id = f"prop-{p['id']}-{target_id}-{uuid.uuid4().hex[:8]}"
                try:
                    from domain.models import TownParticipant
                    participant_obj = db.query(TownParticipant).filter_by(id=p["id"]).first()
                    if participant_obj:
                        ts.propose(db, participant_obj.seat_key, proposal_id, target_id, reason=reason)
                        actions_taken.append({
                            "participant_id": p["id"],
                            "action": "propose",
                            "target_id": target_id,
                            "proposal_id": proposal_id,
                        })
                except Exception:
                    pass
            elif action.get("action") == "say":
                body = action.get("body", "")
                msg_id = f"chat-{p['id']}-{uuid.uuid4().hex[:8]}"
                ts.system_say(db, session_id, msg_id, body, kind="chat", sender_name=p["name"])
                actions_taken.append({"participant_id": p["id"], "action": "say", "message_id": msg_id})
    db.commit()
    return {
        "round_complete": True,
        "actions_taken": len(actions_taken),
        "details": actions_taken,
    }


def apply_room_assignments(
    db: Session,
    session_id: int,
    runner=None,
) -> dict[str, Any]:
    """Apply suggested room assignments for all unassigned participants."""
    if runner is None:
        runner = get_runner()
    session = ts.get_session(db, session_id)
    if session is None:
        return {"error": "session_not_found"}
    participants = ts.list_participants(db, session_id)
    proposals = ts.list_proposals(db, session_id)
    accepted = [p for p in proposals if p.get("status") == "accepted"]
    assignments = runner.suggest_room_assignments(
        participants, accepted, session.room_count, session.room_max_size
    )
    from domain.models import TownParticipant
    applied = 0
    for a in assignments:
        p_id = a.get("participant_id")
        room_num = a.get("room_number")
        reason = a.get("reason", "")
        participant = db.get(TownParticipant, p_id)
        if participant and participant.room_number is None:
            participant.room_number = room_num
            participant.room_reason = reason
            participant.room_assigned_at = ts.utcnow()
            applied += 1
    db.commit()
    return {"applied": applied, "total_assignments": len(assignments)}
