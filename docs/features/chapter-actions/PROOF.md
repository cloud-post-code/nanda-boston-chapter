# Proof Plan

## Definition Of Done
- Two members and their agents complete matching, introduction, messaging, startups, events, groups, polls and invites, with each write read back through the other channel.

## Primary Proof
Type: scenario-testbed

Command:
```bash
.venv/bin/python -m pytest docs/features/chapter-actions/proof/tests -q
```

Expected evidence:
- 8 passed. Writes over MCP are read back over the dashboard API and the reverse.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- Repo `.venv`.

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
