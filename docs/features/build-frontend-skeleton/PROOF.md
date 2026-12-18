# Proof Plan

## Definition Of Done
- In a real browser against the real API, a person can sign up, sees the shell, signs out and signs back in.
- Unauthenticated visits are redirected to sign-in.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/build-frontend-skeleton/proof/tests -q
```

Expected evidence:
- Playwright (Chromium) drives the built dashboard served by the app; assertions on visible text, URL and session state.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- `cd frontend/app && pnpm install && pnpm build` first (the proof fails with that instruction if `dist/` is missing).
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
- None.
