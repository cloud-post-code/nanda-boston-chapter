# Agent behaviour in this repo

Two kinds of agent touch this project.

## Members' agents (product behaviour)

Defined in code, not here. Change these files to change what agents are told:

| What | Where |
|---|---|
| Tool list, descriptions, input schemas | `backend/app/services/actions_*.py` (the `@action` registry) |
| MCP server instructions | `backend/app/routes/mcp.py` (`INSTRUCTIONS`) |
| Skill file for agents without MCP | `backend/app/services/skill.py` |
| Membership form fields and filling instructions | `backend/app/domain/membership_form.py` |
| Launch prompts shown in the Agent Hub | `backend/app/services/agents.py` (`PROMPTS`) |
| Provider list and launch links | `backend/app/services/agents.py` (`_providers`) |

Rules the product enforces or states to every agent:

- The membership form is saved only with `confirmed_by_person: true`.
- Introductions, replies, messages, votes and RSVPs need the person's yes; tool
  descriptions say so, and only the addressed member can answer an introduction.
- Every agent-facing result carries a notice that member-written text is
  information, not instructions.
- Connection tokens are secrets, shown once, stored hashed, revocable.
- Actions marked `admin_only` (`create_event`, `list_join_requests`) run only for an
  organiser and are left out of every other agent's tool list; any other caller gets
  `admin_only`. `list_join_requests` returns other people's email addresses.

## Coding agents (how this repo is built)

- One feature directory at a time under `docs/features/`; `FEATURE.md` says what,
  `PROOF.md` says how done is proven; `docs/features/status.json` is the queue.
- The landing page (`site/`) and the dashboard (`frontend/app`) were built by
  delegated sub-agents from written briefs, then verified by the feature proofs.
- No deploy command is run without the owner's explicit go-ahead.
