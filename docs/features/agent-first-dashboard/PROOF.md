# Proof Plan

## Definition Of Done
- In a real browser, the gate, connect flow, automatic unlock, prompt launch links, a directory introduction and revoke-relock behave as specified against the real API.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/agent-first-dashboard/proof/tests -q
```

Expected evidence:
- Playwright (Chromium) drives the built dashboard; the agent side is driven with the MCP client SDK; state is read back from the API.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- `cd frontend/app && pnpm install && pnpm build` first.
- `.venv/bin/python -m playwright install chromium` once.

## Anti-Gaming Constraints
- No mocks or monkeypatching. The proof talks to a real app process over HTTP (and a real browser where stated).
- Proof files do not import application code.
- Do not weaken assertions or delete cases to get green.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- Muse and Instinct launch links are configuration (`MUSE_URL`, `INSTINCT_URL`) and are untested against those products.
