# Project NANDA Boston chapter

A NANDA chapter whose front door is each member's own AI agent. One website and
one protocol node that deploy together on Railway:

| Service | Folder | What it is |
|---|---|---|
| `app` | `site/`, `backend/`, `frontend/` | The website: landing page at `/`, dashboard from `/hub`, member API and agent gateway (MCP + HTTP), on Railway Postgres. |
| `chapter` | `chapter/` | [`nanda-chapter-kit`](https://github.com/Sharathvc23/nanda-chapter-kit) at a pinned commit: the NANDA chapter protocol node. |

Start with `docs/APP.md` (requirements), `docs/ARCHITECTURE.md`, `docs/PLAN.md`
(phases) and `docs/API.md`.

## How a member joins

1. Sign up on the dashboard. Everything except the Agent Hub is locked.
2. In the Agent Hub, pick an agent and create a connection. Claude and ChatGPT get
   a connector link (`/mcp/<token>`); any other agent gets a prompt to paste that
   points at `/skill.md`.
3. Tell the agent to set up the membership. It fetches the form, fills it from what
   it knows, shows it to the person, and submits after they confirm.
4. The dashboard unlocks on the agent's first call. From then on the agent can do
   everything the dashboard can.

## Run locally

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python -r backend/requirements-dev.txt
cp backend/.env.example backend/.env
(cd frontend/app && pnpm install && pnpm build)
(cd backend/app && FRONTEND_DIST=../../frontend/app/dist ../../.venv/bin/python -m uvicorn main:app --reload --port 8000)
```

The whole site is then on http://localhost:8000: landing page at `/`, dashboard at
`/hub`. To work on the dashboard with hot reload, also run:

```bash
(cd frontend/app && pnpm dev)                           # dashboard on :5173, proxies to :8000
```

## Check

```bash
(cd frontend/app && pnpm build)                         # browser proofs use the built dashboard
.venv/bin/python -m playwright install chromium         # once
.venv/bin/python -m pytest -q                           # all feature proofs
$HOME/.claude/scripts/gate
```

Each feature's contract and proof live in `docs/features/<feature>/`.

## Deploy on Railway

One project, three services. Nothing here deploys by itself.

1. **Postgres**: add Railway's Postgres.
2. **app**: service from this repo, root directory `/`, config file `railway.json`.
   Variables: `DATABASE_URL=${{Postgres.DATABASE_URL}}`, `APP_URL` (its public https
   URL), `CHAPTER_NODE_URL`, `ADMIN_EMAILS`, optional `MUSE_URL`,
   `INSTINCT_URL`. Migrations run on start. This one service is the whole
   website; the landing page in `site/` is built into its image.
3. **chapter**: service from this repo, root directory `chapter`, config file
   `chapter/railway.json`, a volume at `/data`, one replica. Variables in
   `chapter/.env.example`. See `chapter/README.md`.

Then attach domains, and register the chapter node on the NANDA Index
(`nanda-chapter index register`, DNS TXT challenge, `index verify`).

## Credits

The chapter node and the chapter protocol are Sharath VC's work (MIT). Logos and
colours come from the Project NANDA brand kit (`projnanda/projnanda`); agent address
verification uses the NANDA Index (`projnanda/nanda-index-v2`). The landing
page follows the Bay Area chapter's. The dashboard starts from
[satnaing/shadcn-admin](https://github.com/satnaing/shadcn-admin) (MIT).
