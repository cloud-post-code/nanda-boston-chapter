# Proof Plan

## Definition Of Done
- Only an admin can create an event, by any route, and only admins are offered the means to.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/admin-only-events -q
```

Expected evidence:
- Over REST and MCP a member's `create_event` is refused with `admin_only` and no event appears;
  an admin's succeeds and the member then sees the event.
- The MCP tool list and `GET /api/actions` omit admin-only tools for a member and include them
  for an admin.
- In the browser a member's Events page has no "Create Event" button; an admin's has it and
  creating an event through it works.

## Environment And Data
- Built dashboard, Chromium, temp SQLite, `ADMIN_EMAILS=organiser@example.com`.

## Anti-Gaming Constraints
- Real app process, official MCP client, real browser; no mocks.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- None.
