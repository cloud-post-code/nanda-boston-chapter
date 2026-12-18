# Static homepage with a join form

## Summary
A static-only copy of the chapter homepage, published on GitHub Pages. Visitors join by leaving
their name and email; there is no account, password or login for them. Organisers see who joined
on a page in the dashboard.

## Desired Behavior
- The static site is the landing page with every "Join chapter" button leading to a join page,
  and no "Member sign in" link.
- The join page asks for name and email, both required, and confirms on the page when recorded.
- Each join is stored once per email in the chapter database with name, email, where it came
  from and when.
- An organiser (admin) sees the list, newest first, on a "Join requests" page in the dashboard
  and can copy it as CSV. Nobody else can read it.

## Scope
- `scripts/build_static_site.py` builds the static site from `site/` plus the join page.
- `POST /api/join` on the member app, callable from the static site's address only.
- `list_join_requests` action (admins only) and the dashboard page that shows it.

## Non-Goals
- Sending email to people who join.
- Turning a join request into a member account.
- Removing sign-up from the full site on Railway.

## Scenarios
- A visitor clicks "Join Chapter", enters name and email, submits, and sees a confirmation.
- The same email submitted twice is stored once and still gets the confirmation.
- A missing name or a malformed email is refused with a message and nothing is stored.
- A bot that fills the hidden field gets a normal answer and nothing is stored.
- A member who is not an admin is refused the list; a signed-out visitor is refused too.

## Constraints
- The list holds other people's email addresses: it is never public and never in the static site.
- The static site has no build step of its own on GitHub: plain files.
- Browsers may call `/api/join` only from the origins named in `JOIN_ORIGINS`.

## Implementation Routing
- Required skills: coding-python-backend, coding-frontend, coding-proof-author
