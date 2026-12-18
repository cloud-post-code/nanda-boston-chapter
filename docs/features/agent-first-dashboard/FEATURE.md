# Agent-first dashboard

## Summary
The dashboard home is an Agent Hub. It walks a member through connecting their agent, keeps every other page locked until that happens, and afterwards launches prepared prompts in the member's agent.

## Desired Behavior
- With no connected agent, the home page shows the connect flow and every other route redirects to it; other navigation items are locked.
- The connect flow lets the member choose Claude, ChatGPT, Muse, Instinct or another agent, creates a connection, and shows the connector link or paste-in prompt once.
- When the agent makes its first call, the hub unlocks by itself.
- Unlocked, the hub shows prompt cards that open in Claude or ChatGPT (or copy), pending actions, upcoming events and the member's connected agents with revoke.
- Members, Startups, Events, Groups, Messages, Polls, Invites, Chapter and Profile pages work through the same actions agents use.

## Scope
- `/` Agent Hub, `/members`, `/startups`, `/events`, `/groups`, `/messages`, `/polls`, `/invites`, `/chapter`, `/profile`.

## Non-Goals
- Organiser admin screens.
- Calendar grid view (events list only).

## Scenarios
- Locked member opens `/members` by URL → lands on `/` with 'Connect your agent'.
- Member creates a Claude connection, the agent calls in, and within seconds the hub greets them and the navigation unlocks.
- Prompt cards link to `https://claude.ai/new?q=…` and `https://chatgpt.com/?q=…` with the prompt encoded.
- Member requests an introduction from the directory; the other member sees it in pending actions.
- Revoking the last active connection locks the dashboard again.

## Constraints
- The gate is enforced by the router and by the API, not only by hiding links.
- No third-party logos; provider names as text.

## Implementation Routing
- Required skills: coding-frontend, coding-proof-author
