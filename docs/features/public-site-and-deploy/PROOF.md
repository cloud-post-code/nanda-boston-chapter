# Proof Plan

## Definition Of Done
- The landing page, served by the app at `/`, passes structure, asset and link checks in a real browser.
- Each service has valid Railway configuration; the chapter node pins a full commit.

## Primary Proof
Type: e2e

Command:
```bash
.venv/bin/python -m pytest docs/features/public-site-and-deploy/proof/tests -q
```

Expected evidence:
- Playwright loads the page from the running app and asserts sections, links and absence of failed or `/api` requests.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- `.venv/bin/python -m playwright install chromium` once.

## Anti-Gaming Constraints
- No mocks or monkeypatching. The proof talks to a real app process over HTTP (and a real browser where stated).
- Proof files do not import application code.
- Do not weaken assertions or delete cases to get green.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- The two Docker images have not been built (Docker was not running on the build machine) and nothing is deployed. The first deploy of each service is the remaining check.
