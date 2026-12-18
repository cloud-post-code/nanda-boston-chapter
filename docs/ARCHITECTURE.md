# Architecture

Authoritative for this repo.

## Services (Railway)

| Service | Source | Runtime | State | Public |
|---|---|---|---|---|
| `app` | repo root `Dockerfile` (`site/`, `backend/`, `frontend/`) | FastAPI serving the landing page and the built React dashboard, one origin | Railway Postgres | landing page, dashboard, API, agent gateway |
| `chapter` | `chapter/` | `nanda-chapter-kit` at a pinned commit | Railway volume at `/data` (SQLite, chapter key) | NANDA chapter protocol |
| `Postgres` | Railway managed | | | private |

The landing page and the member app are one website on one address. The
division is between that website and the chapter node: the app has no runtime
dependency on the node, and the link between them is a URL in an environment
variable (`CHAPTER_NODE_URL`).

Inside the website the landing page stays separable in code: `site/` is plain
files in its own folder and makes no API calls, so it renders when the
database is down.

## Member app

```
dashboard (React)  ─┐
                    ├─►  POST /api/actions/{name}  ─┐
agents over HTTP   ─┘    (session cookie or Bearer) │
                                                    ├─► action registry ─► services ─► SQLAlchemy ─► Postgres
agents over MCP    ───►  POST /mcp/{token}  ────────┘
```

- **Action registry.** Each capability is one action: a name, a description, a
  Pydantic input model and a handler. `GET /api/actions` lists them with JSON
  Schemas. The dashboard calls them over REST; the MCP endpoint publishes the
  same list as tools. Parity between dashboard and agent holds by construction.
- **Layers.** `routes` (HTTP only) → `services` (actions, business rules) →
  `domain` (models, form definition) → `infra` (database session, security).
  No business logic in routes.
- **Auth.** People: email + password (scrypt), opaque session cookie
  (`HttpOnly`, `SameSite=Lax`, `Secure` outside local). Agents: a personal
  connection token, stored as SHA-256, presented in the MCP URL path or as a
  Bearer header.
- **The gate.** A session-authenticated call to any gated action without an
  active agent connection returns `403 {"detail": {"code": "agent_required"}}`.
  The dashboard enforces the same rule in its router.
- **MCP.** Stateless streamable HTTP: JSON-RPC over `POST`, JSON responses,
  `initialize`, `tools/list`, `tools/call`, `ping`. No SSE stream; `GET`
  returns 405 as the spec allows.
- **Database.** SQLAlchemy 2 models, Alembic migrations, `DATABASE_URL`.
  Postgres in every deployed environment; SQLite only in tests.

## Frontend

`frontend/app` is `satnaing/shadcn-admin` adapted in place (Vite, React,
TanStack Router, shadcn/ui). It talks to the API only through one client
module. In production the built files are served by the FastAPI app, so the
dashboard and API share an origin and the session cookie needs no CORS.

## Site

Plain HTML, CSS and JS in `site/`, no build step. The app serves it
(`SITE_DIR`): `/` is the landing page and its links to `/sign-up` and
`/sign-in` are ordinary same-site links.

## Page routing

| Path | Served |
|---|---|
| `/` | `site/index.html` |
| a file that exists in `site/` or the dashboard build | that file |
| `/api/*`, `/mcp*`, `/health`, `/skill.md`, `/llms.txt` | the API, never a page |
| anything else (`/hub`, `/members`, `/sign-in`, ...) | the dashboard, which routes in the browser |

The Agent Hub is `/hub`. The dashboard links to `/` with a full page load.

## Organiser-only actions

An action registered with `admin_only=True` runs only for members whose role is
`admin` (set from `ADMIN_EMAILS` at sign-up) and is omitted from the MCP tool list
and `GET /api/actions` for everyone else. Today: `create_event` and
`list_join_requests`.

## Static site (GitHub Pages)

`scripts/build_static_site.py` builds a static-only copy of the landing page from
`site/` with a join form (name and email) in place of sign-up and sign-in. It is
published from its own repository on GitHub Pages. The form posts to
`POST /api/join` on the app, which stores a `join_requests` row; the app allows that
cross-site call only from `JOIN_ORIGINS` and never with cookies. Organisers read the
list through the admin-only `list_join_requests` action (dashboard page
`/signups`). The list is never part of the static site.

## Chapter node

Not forked. `chapter/Dockerfile` installs the kit from the pinned commit and
runs its own entrypoint. Upgrades are a one-line commit change.

## Constraints

- Bind to `PORT`; read all configuration from the environment.
- No provider-specific runtime APIs in application code.
- Functions ≤100 lines, ≤5 positional parameters, lines ≤100 characters.
