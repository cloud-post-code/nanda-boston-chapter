# Proof Plan

## Definition Of Done
- A real app process answers health, sign-up, sign-in, sign-out and me as specified.
- Anonymous calls to protected endpoints are refused.

## Primary Proof
Type: api

Command:
```bash
.venv/bin/python -m pytest docs/features/build-api-layer/proof/tests -q
```

Expected evidence:
- 8 passed; each test drives a uvicorn process over HTTP on a throwaway database.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- None beyond the repo `.venv`. The fixture starts the app on a free port with a temporary SQLite file.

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
- None.
