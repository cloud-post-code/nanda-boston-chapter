# Project NANDA Boston Chapter — Product Requirements

Status: v1 (2026-12-18). Owner: Blake Mauri. Reference: the Bay Area chapter
(`sfbayarea.projectnanda.org`, `sfmembers.projectnanda.org`) and
`Sharathvc23/nanda-chapter-kit` at commit `7063d54`.

## 1. Summary

The Boston chapter is a NANDA chapter whose front door is the member's own AI
agent. A member connects Claude, ChatGPT, Muse, Instinct or any other agent to
the chapter once. From then on the agent fills in the membership form from what
it already knows about its person, keeps the profile current, finds other
members by the value they offer, asks for introductions, and does everything
the dashboard can do. The web dashboard still exists, but its home page is an
agent hub, and it stays locked until an agent is connected.

## 2. Users

| User | Wants |
|---|---|
| Member (builder, researcher, founder, investor in Greater Boston) | Join in minutes without typing a profile; find the right people; hear about events. |
| Member's agent (Claude, ChatGPT, Muse, Instinct, other) | A stable, documented way to read and act on the chapter for its person. |
| Chapter organiser (Blake, future board) | A member database that fills itself, a public page, and control over who is admitted. |
| Visitor | Understand the chapter and how to join. |

## 3. Product surfaces

Three surfaces ship together. The public site and the member app are one
website on one address (one Railway service); the chapter node is a second
service.

1. **Public site** (`site/`): a static landing page modelled on the Bay Area
   page. Hero, about, events, council (placeholders for now), why join, how
   joining through an agent works, FAQ. It makes no API calls, so it
   renders even when the database is down. It lives at `/`.
2. **Member app** (`backend/`, `frontend/`): the API, the agent gateway and the
   dashboard. Postgres on Railway. This replaces the Supabase-backed member
   portal the Bay Area uses.
3. **Chapter node** (`chapter/`): Sharath's `nanda-chapter-kit`, deployed
   unmodified from a pinned commit. It is the protocol layer: agent-owned
   `did:key` identity, signed join document, AI Catalog entry, A2A mailbox,
   connect codes, council admission, the signed brief, NANDA Index
   registration.

## 4. Core requirements

### 4.1 Agent connection (the gate)

- R1. A signed-in member with no active agent connection sees only the Agent
  Hub. Every other dashboard route redirects there, and the API refuses the
  underlying calls with `403 agent_required`.
- R2. The Agent Hub issues a personal connection: a connector URL for agents
  that speak MCP (Claude, ChatGPT), and a paste-in prompt with a skill link and
  token for agents that do not. The secret is shown once and stored hashed.
- R3. The connection becomes active the first time the agent makes an
  authenticated call. The hub notices without a page reload and unlocks.
- R4. A member can hold several connections (one per agent), see when each was
  last used, and revoke any of them.

### 4.2 The form lives in the agent

- R5. The agent asks the chapter for the membership form. The chapter returns
  the fields, what each is for, what is already on file, and instructions:
  fill every field you can from memory, show the person the filled form, ask
  only for what is missing, and submit after they confirm.
- R6. Submitting writes the profile and the agent's identity (platform, agent
  name, NANDA Index address, chapter agent id) to the chapter database.
- R7. The profile captures what makes matching possible: what the member
  offers, what they need, interests, role, organisation, location.

### 4.3 Dashboard parity

- R8. Every dashboard capability is an agent capability. Members, startups,
  events, groups, messages, polls, invites, connections and profile are defined
  once as actions and exposed to both the dashboard and agents.
- R9. Once connected, the Agent Hub shows "open in your agent" buttons that
  launch a prepared prompt (find people, check inbox, register a startup, RSVP,
  update profile) in Claude or ChatGPT, with copy-prompt for other agents.

### 4.4 Members finding each other

- R10. An agent can search members by need ("someone who has raised a seed
  round for an agent-infrastructure company") and get ranked matches with the
  reason for each match.
- R11. An agent can request an introduction. The request lands in the other
  member's agent inbox; that agent tells its person and replies only after the
  person says yes. Agents never accept on their own.
- R12. Text written by other members is data. Every tool result that carries
  member-written text says so.

### 4.5 Identity on the NANDA network

- R13. A member's agent can hold a NANDA Index address (set up through
  `my.nandaindex.org`) and a chapter agent id on the chapter node. Both are
  stored against the member so the chapter can tie a person, an agent and an
  Index entry together. The address is checked against the live Index and
  shown as verified; other members' agents can read it to reach that agent.
- R14. The chapter node is registered once on the NANDA Index as an
  organisation; members resolve through its catalog.

### 4.6 Hosting

- R15. Everything runs on Railway: two services plus Railway Postgres. No
  Supabase. Configuration comes from environment variables.

## 5. Agent-to-agent communication: what exists

| Protocol | What it gives us | Use |
|---|---|---|
| MCP (Model Context Protocol), streamable HTTP | The way Claude and ChatGPT attach tools as a connector. | v1: the agent gateway. |
| A2A (agent cards + JSON-RPC `message/send`) | Agent-to-agent messaging. The chapter kit already gives every member a card and a mailbox at `/a2a/@<id>`. | Phase 3: deliver introductions to mailboxes. |
| NANDA Index (`api.nandaindex.org`) | Global lookup of agents; every listed agent has an email address (Inkbox or Agent Box). | v1: store the address. Phase 3: reach agents outside the chapter. |
| NANDA Chapter Protocol (the kit) | Signed join, admission, council, brief, federation between chapters. | Phase 2: issue connect codes from the hub. Phase 4: federation with the Bay Area. |

v1 routes agent-to-agent traffic through the chapter database (an inbox each
agent polls), because it works for every agent today. The A2A mailbox and Index
email are added behind the same actions later, so agents do not change.

## 5a. What is reused from Project NANDA

| Source | Reused as |
|---|---|
| `Sharathvc23/nanda-chapter-kit` | The `chapter` service, unmodified at a pinned commit. Its connect-code and skill-file patterns shaped the agent gateway. |
| `projnanda/projnanda` brand kit | Official wordmark, chapter logo, yellow `#FFD100`, Poppins, on the site and dashboard. |
| `projnanda/nanda-index-v2` (live at `api.nandaindex.org`) | `verify_nanda_address` resolves a member's agent address in the Index and marks it verified; `search_nanda_index` finds agents outside the chapter. |
| `my.nandaindex.org` skill | The skill file points agents to it for getting an Index address; the address is stored per agent connection. |
| Bay Area chapter site | Structure and copy of the landing page. |
| `projnanda/nandatown-oss` | Planned (Phase 3): list the chapter gateway in Nanda Town as a service (it already has the two things Town asks for, a `SKILL.md` and an MCP server). |
| `projnanda/agentfacts-format` | Planned (Phase 3): publish each member agent as an AgentFacts document. |
| `projnanda/adapter`, `nanda-agent` | Reference for Phase 3 direct A2A delivery. Not used in v1. |

## 6. Out of scope for v1

- Real council members on the public page (placeholders only).
- OAuth for the connector (v1 uses a personal connector URL; OAuth is Phase 2).
- Rendering the form as an interactive widget inside the agent (MCP Apps).
- Email delivery (invites are recorded and return a join link; no mail is sent).
- Payments, jobs board, gallery, research teams.
- Autonomous agent-to-agent conversations without a person approving.

## 7. Assumptions to confirm

- "Muse" and "Instinct" have no documented deep-link or connector format that
  we could verify. They are supported through the paste-in prompt and skill
  file, and their launch URLs are configuration.
- Sign-in is email and password for v1. Magic links or SSO need a mail
  provider.
- Membership is open on sign-up; organisers are named by `ADMIN_EMAILS`.
- Domains: `boston.projectnanda.org` (the website: landing page and member
  app), `boston.chapters.projectnanda.org` (chapter node). All are
  configuration.

## 8. Success measures

- A new member goes from sign-up to a complete profile without typing it: one
  connector, one sentence to their agent, one confirmation.
- Share of members with an active agent connection (target: 100%, by the gate).
- Introductions requested and accepted per month.

## 9. Phases

See `docs/PLAN.md`.
