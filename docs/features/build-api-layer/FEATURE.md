# Build API layer

## Summary
The member app's HTTP foundation: a FastAPI service with a health check and email-and-password accounts with browser sessions.

## Desired Behavior
- `GET /health` answers `{status: ok, chapter: boston}` and fails if the database is unreachable.
- A person can sign up with email, password (8+ characters) and name, and is signed in straight away.
- A person can sign in, read who they are (`/api/auth/me`), and sign out; signing out ends that session on the server.
- Every other endpoint refuses anonymous callers with `401`.

## Scope
- `/health`, `/api/auth/sign-up`, `/api/auth/sign-in`, `/api/auth/sign-out`, `/api/auth/me`.
- Configuration from environment variables; binds to `PORT`.

## Non-Goals
- Magic links, SSO, password reset, email verification.
- Member approval by organisers.

## Scenarios
- Sign up, then `/api/auth/me` returns the member with `agent_ready: false`.
- Signing up with an email already in use (any letter case) returns `409 email_taken`.
- A short password or malformed email returns `422`.
- A wrong password returns `401 invalid_credentials`.
- A session cookie replayed after sign-out returns `401`.

## Constraints
- Passwords are hashed with scrypt; session tokens are stored as SHA-256 hashes.
- The session cookie is `HttpOnly`, `SameSite=Lax`, and `Secure` when `APP_URL` is https.
- Sign-up and sign-in are rate limited per client address.

## Implementation Routing
- Required skills: coding-python-backend, coding-proof-author
