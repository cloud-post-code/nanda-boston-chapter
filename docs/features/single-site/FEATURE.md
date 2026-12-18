# One site

## Summary
The public landing page and the member dashboard are one website on one address, served by
one Railway service. The chapter node (Sharath's kit) stays a separate service.

## Desired Behavior
- `/` is the Boston chapter landing page for everyone, signed in or not.
- "Join chapter" and "Member sign in" on the landing page open `/sign-up` and `/sign-in` on the
  same address, with or without JavaScript.
- After sign-up or sign-in the member lands on the Agent Hub at `/hub`.
- Every other dashboard page keeps its address (`/members`, `/events`, ...). A locked member is
  sent to `/hub`.
- The dashboard's logo and the chapter page link back to the landing page.
- The API, the agent gateway (`/mcp`), `/skill.md`, `/llms.txt` and `/health` are unchanged.

## Scope
- The app serves the files in `site/` and the built dashboard from one origin.
- One Docker image and one Railway service for both; the separate `site` service is removed.

## Non-Goals
- Restyling either the landing page or the dashboard.
- Merging the chapter node into this service.
- Rewriting the landing page in React.

## Scenarios
- A visitor opens `/`, sees the landing page, clicks "Join chapter", creates an account and is
  on `/hub` with "Connect your agent", all on one address.
- A signed-out visitor opening `/hub` or `/members` is sent to `/sign-in`.
- An unknown `/api/...` path answers 404 JSON, never a page.
- A path that tries to leave the served folders (`/..%2f..`) never returns a file from outside.

## Constraints
- The landing page still makes no API calls: it renders if the database is down.
- `site/` stays plain HTML/CSS/JS in its own folder, so the page can be edited without touching
  the dashboard code.

## Implementation Routing
- Required skills: coding-python-backend, coding-frontend, coding-proof-author
