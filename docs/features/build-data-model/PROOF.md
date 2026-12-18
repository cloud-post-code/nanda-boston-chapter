# Proof Plan

## Definition Of Done
- Migrations build the schema and match the models on SQLite and on Postgres.
- The app serves sign-up on a migrated database.

## Primary Proof
Type: migration

Command:
```bash
.venv/bin/python -m pytest docs/features/build-data-model/proof/tests -q
```

Expected evidence:
- 2 passed on SQLite; 4 passed when `PROOF_POSTGRES_URL` points at a Postgres database (run 2026-12-18 against PostgreSQL 14).

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- Optional: `PROOF_POSTGRES_URL=postgresql://user@host:port/db` (UTF-8 database). Without it the Postgres cases are skipped.

## Anti-Gaming Constraints
- No mocks or monkeypatching. The proof talks to a real app process over HTTP (and a real browser where stated).
- Proof files do not import application code except the Alembic metadata check, which is the point of a migration proof.
- Do not weaken assertions or delete cases to get green.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- Not yet run against Railway's managed Postgres; run the primary command with `PROOF_POSTGRES_URL` set to the Railway database's public URL after provisioning.
