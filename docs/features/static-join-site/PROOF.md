# Proof Plan

## Definition Of Done
- A visitor on the built static site can join with name and email and an admin then sees that
  person in the dashboard; nobody else can read the list.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/static-join-site -q
```

Expected evidence:
- The static site, built by the script and served from its own origin, has no sign-in or sign-up
  links; its join form posts cross-origin to the real app and shows the confirmation.
- The join is in the database once per email; invalid input and the bot field store nothing.
- `list_join_requests` answers an admin and refuses a member (403) and a visitor (401).
- The dashboard's Join requests page shows the person to the admin; a member has no such link.

## Environment And Data
- Built dashboard, Chromium, temp SQLite. The app runs with `ADMIN_EMAILS` and `JOIN_ORIGINS`
  set for the test.

## Anti-Gaming Constraints
- Real app process, real browser, real cross-origin request; no mocked routes.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- GitHub Pages hosting itself is checked by hand after publishing.
