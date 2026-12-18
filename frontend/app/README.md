# Project NANDA Boston: member dashboard

The React dashboard of the member app. Adapted in place from
[satnaing/shadcn-admin](https://github.com/satnaing/shadcn-admin) (MIT, see
`LICENSE`): Vite, React, TanStack Router and Query, shadcn/ui.

Product and architecture: `docs/APP.md`, `docs/ARCHITECTURE.md`, `docs/API.md`
at the repo root.

## Run

```sh
pnpm install
VITE_API_PROXY=http://127.0.0.1:8010 pnpm dev --port 5180
```

The dev server proxies `/api`, `/mcp`, `/skill.md`, `/llms.txt` and `/health`
to `VITE_API_PROXY` (default `http://localhost:8000`). The app always calls
the API with relative URLs; in production FastAPI serves `dist/` on the same
origin.

## Check

```sh
pnpm lint
pnpm build   # tsc -b, then vite build into dist/ (assets under dist/assets)
pnpm test    # vitest in a headless Chromium; run `pnpm exec playwright install chromium` once
```

## Layout

- `src/lib/api.ts`: the only module that calls the API. Throws `ApiError`
  with `status` and `code`.
- `src/lib/types.ts`: every API shape, and the action map behind `callAction`.
- `src/hooks/`: TanStack Query hooks over `api.ts`.
- `src/routes/_authenticated/route.tsx`: the gate. No session goes to
  `/sign-in`; no connected agent goes to `/` (the Agent Hub).
- `src/features/`: one folder per page.
