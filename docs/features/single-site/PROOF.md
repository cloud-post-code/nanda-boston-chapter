# Proof Plan

## Definition Of Done
- One running app process serves the landing page at `/` and the dashboard under the same
  address, and a visitor can go from the landing page to a signed-up member on the Agent Hub.
- Existing dashboard, gateway and landing-page proofs still pass against that one process.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/single-site -q
```

Expected evidence:
- `/` returns the landing page (Boston hero, council placeholders); its styles, script and
  images load from the same host; no request goes to `/api`.
- Clicking "Join chapter" reaches `/sign-up` on the same host; creating an account ends on
  `/hub` showing "Connect your agent".
- Signed out, `/hub` and `/members` end on `/sign-in`.
- The dashboard logo link returns to the landing page.
- Unknown `/api/...` is 404 JSON; an escaping path returns no file from outside.

## Environment And Data
- Built dashboard (`cd frontend/app && pnpm build`), Chromium for Playwright, temp SQLite.

## Anti-Gaming Constraints
- Real uvicorn process and real browser; no mocked routes; one base URL for every step.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- The Docker image and Railway deployment are not exercised by this proof.
