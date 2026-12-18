# Build data model

## Summary
The chapter database on Postgres: members, sessions, agent connections, startups, events, groups, introductions, messages, polls and invites, created by migrations.

## Desired Behavior
- `alembic upgrade head` builds the whole schema on an empty Postgres database.
- The migrations and the models agree: `alembic check` reports no drift.
- The app starts on a migrated database without creating tables itself.

## Scope
- SQLAlchemy models, one initial Alembic migration, `DATABASE_URL` handling (Railway's `postgresql://` form included).

## Non-Goals
- SQLite in any deployed environment (tests only).
- Data import from the Bay Area portal.

## Scenarios
- Fresh database → upgrade → 13 tables present.
- A member signs up against the migrated database with `AUTO_CREATE_SCHEMA=false`.

## Constraints
- Timestamps are timezone-aware UTC.
- Deleting a member cascades to their rows.
- Agent connection tokens and session tokens are stored only as hashes.

## Implementation Routing
- Required skills: coding-python-backend, coding-proof-author
