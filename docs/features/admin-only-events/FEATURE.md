# Only organisers create events

## Summary
Chapter events are created by organisers (admins). Members and their agents can see events and
RSVP, but cannot create them.

## Desired Behavior
- `create_event` works for an admin, from the dashboard or through their agent.
- For anyone else it is refused with `admin_only`, and it is not in the tool list their agent sees.
- The Events page shows the "Create Event" button only to admins.
- The same rule hides `list_join_requests` from non-admin agents.

## Scope
- An `admin_only` marker on actions, enforced where actions run and where they are listed.
- The Events page in the dashboard.

## Non-Goals
- Editing or deleting events.
- Changing who can create groups, polls or startups.

## Scenarios
- A member's agent lists its tools: no `create_event`. Calling it anyway returns `admin_only`.
- An admin's agent lists its tools: `create_event` is there and works.
- A member opens Events: no "Create Event" button. An admin sees it and can create one.

## Constraints
- Enforced on the server; hiding the button is not the protection.

## Implementation Routing
- Required skills: coding-python-backend, coding-frontend, coding-proof-author
