import { createFileRoute, redirect } from '@tanstack/react-router'

// In production the server answers `/` with the landing page, so the dashboard
// only sees this path under the Vite dev server.
export const Route = createFileRoute('/')({
  beforeLoad: () => {
    throw redirect({ to: '/hub' })
  },
})
