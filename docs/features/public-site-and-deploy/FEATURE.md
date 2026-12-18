# Public site and Railway packaging

## Summary
The static Boston landing page, the chapter node, and the configuration that stands the services up together on Railway. Since `single-site`, the landing page ships inside the app service.

## Desired Behavior
- The landing page renders hero, about, join-with-your-agent, events, council (placeholders), why join and FAQ, without calling the API.
- Join and sign-in links are plain links to `/sign-up` and `/sign-in` on the same site, and work with JavaScript off.
- The repo carries a Dockerfile for the app (which includes the landing page) and the chapter node, and one `.railway/railway.ts` describing both services, Postgres and the volume; the chapter node is `nanda-chapter-kit` at a pinned commit.

## Scope
- `site/`, `chapter/`, root `Dockerfile`, `.railway/railway.ts`, deployment section of `README.md`.

## Non-Goals
- Running the deployment (needs the owner's go-ahead).
- Real council members.
- DNS and NANDA Index registration.

## Scenarios
- Open `/`: every referenced file loads and all seven sections exist.
- 'Join chapter' links to `/sign-up`.
- Council cards read 'To be announced'.

## Constraints
- The landing page makes no request to the API.
- No build step for the site.

## Implementation Routing
- Required skills: coding-proof-author
