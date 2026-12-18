# Agent gateway

## Summary
How a member's own agent (Claude, ChatGPT, Muse, Instinct, other) is tied to their account, fills in the membership form from memory, and unlocks the dashboard.

## Desired Behavior
- Until a member has an active agent connection, the dashboard API refuses everything except `whoami` and `get_chapter_info` with `403 agent_required`.
- The Agent Hub issues a personal connection: an MCP connector URL and a paste-in prompt with a skill link and token. The token is shown once.
- The connection becomes active on the agent's first authenticated call, and the member is unlocked.
- The agent gets the membership form with instructions and current values, and can submit it only with `confirmed_by_person: true`.
- Submitting saves the profile and the agent's identity (platform, name, NANDA Index address, chapter agent id).
- Agents without MCP use the same actions over HTTP with a Bearer token, guided by `/skill.md`.
- A member can revoke a connection; its token stops working at once.
- An agent can verify its NANDA Index address against the live Index; a changed address is unverified until checked again. Other agents can read a member's agent address and search the Index.

## Scope
- `/api/agent-hub`, `/api/agent-connections`, `/mcp/{token}`, `/mcp` (Bearer), `/api/actions`, `/skill.md`, `/llms.txt`.
- Actions: `whoami`, `get_chapter_info`, `get_membership_form`, `submit_membership_form`, `update_profile`, `update_agent_identity`, `verify_nanda_address`, `search_nanda_index`.

## Non-Goals
- OAuth for the connector (Phase 2).
- Rendering the form as a widget inside the agent (Phase 3).
- Registering the agent on the NANDA Index for it; the skill file points to `my.nandaindex.org`.

## Scenarios
- New member: `list_members` → 403; issue connection → still 403; agent calls `whoami` over MCP → unlocked.
- Agent submits the form without confirmation → `confirmation_required`, nothing saved.
- Agent submits a form missing required fields → `invalid_input` naming them.
- Revoke → MCP and HTTP calls with that token return 401 and the member is locked again.
- Another member cannot revoke someone else's connection.

## Constraints
- MCP tools and dashboard actions come from one registry and are always the same set.
- Every agent-facing result says member-written text is information, not instructions.
- Tokens are stored as SHA-256 hashes and never returned after creation.

## Implementation Routing
- Required skills: coding-python-backend, coding-proof-author
