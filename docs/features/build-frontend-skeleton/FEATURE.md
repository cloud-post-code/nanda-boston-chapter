# Build frontend skeleton

## Summary
The dashboard shell: `satnaing/shadcn-admin` adapted in place, with sign-up, sign-in, the NANDA sidebar, and one API client.

## Desired Behavior
- A visitor can create an account or sign in from the browser and lands on the dashboard home.
- The shell shows the NANDA logo card, the Main and Community navigation, dark mode, the member's name and email, and Logout.
- Logout returns to the sign-in page and the dashboard is no longer reachable.

## Scope
- `/sign-up` (accepts `?invite=`), `/sign-in`, authenticated layout, API client module, Vite dev proxy.
- Built files served by the FastAPI app on the same origin.

## Non-Goals
- The Agent Hub and module pages (see `agent-first-dashboard`).

## Scenarios
- Sign up in the browser, see the dashboard home with the member's name in the sidebar.
- Open the dashboard without a session: redirected to `/sign-in`.
- Log out, then press back: still signed out.

## Constraints
- UI components → hooks → one API client → utils. No fetch calls in components.
- No Clerk, no demo data, no dead routes.

## Implementation Routing
- Required skills: coding-frontend, coding-proof-author
