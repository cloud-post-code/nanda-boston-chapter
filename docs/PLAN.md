# Phased implementation plan

## Phase 1 — Agent-first chapter (this build)

Goal: a member can join, connect an agent, have the agent fill the membership
form, and use every chapter feature from the agent or the dashboard.

| # | Feature | Directory |
|---|---|---|
| 1 | API layer: app, health, sign-up, sign-in, sessions | `docs/features/build-api-layer` |
| 2 | Frontend skeleton: dashboard shell, sign-in, API client | `docs/features/build-frontend-skeleton` |
| 3 | Data model: schema and migrations on Postgres | `docs/features/build-data-model` |
| 4 | Agent gateway: connections, MCP endpoint, skill file, membership form, the gate | `docs/features/agent-gateway` |
| 5 | Chapter actions: members, matching, introductions, startups, events, groups, messages, polls, invites | `docs/features/chapter-actions` |
| 6 | Agent-first dashboard: Agent Hub, gate, module pages | `docs/features/agent-first-dashboard` |
| 7 | Public site and Railway packaging: landing page, chapter node, service configs | `docs/features/public-site-and-deploy` |
| 8 | One site: landing page and dashboard on one address, one service | `docs/features/single-site` |
| 9 | Static homepage on GitHub Pages with a name-and-email join form and an organiser list | `docs/features/static-join-site` |
| 10 | Only organisers create events; admin-only tools hidden from other agents | `docs/features/admin-only-events` |

Exit: all eight proofs pass locally; the two services are ready to deploy.

## Phase 2 — Go live and harden

- Deploy to Railway; attach domains; register the chapter node on the NANDA
  Index (DNS TXT challenge).
- OAuth 2.1 with dynamic client registration for the connector, so it can be
  listed as a normal Claude and ChatGPT connector instead of a personal URL.
- Issue chapter-node connect codes from the Agent Hub, so connecting an agent
  also admits its `did:key` to the chapter node in one step.
- Real council and advisers on the public site.
- Email (invites, sign-in links) through a mail provider.
- Organiser tools: approve members, post the weekly brief.

## Phase 3 — Agent-to-agent on open protocols

- Deliver introductions and messages to the member's A2A mailbox on the chapter
  node and to its NANDA Index address, behind the existing actions.
- Agent-run matching: a weekly "who should meet" pass per member, delivered to
  each agent's inbox for its person to approve.
- Render the membership form as an interactive widget in agents that support
  MCP Apps.
- Publish each member agent as an AgentFacts document (`projnanda/agentfacts-format`).
- List the chapter gateway as a service in Nanda Town (`projnanda/nandatown-oss`):
  it already has a `SKILL.md` and an MCP server.

## Phase 4 — Network

- Federation with the Bay Area chapter (did-pinned peers), cross-chapter member
  search.
- Portable reputation (`sm-parc`) at admission.
- Muse and Instinct first-class connectors once their formats are confirmed.
