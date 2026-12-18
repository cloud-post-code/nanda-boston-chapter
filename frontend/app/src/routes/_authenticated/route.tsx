import { createFileRoute, redirect } from '@tanstack/react-router'
import { ApiError } from '@/lib/api'
import { meQueryOptions } from '@/hooks/use-session'
import { AuthenticatedLayout } from '@/components/layout/authenticated-layout'

export const Route = createFileRoute('/_authenticated')({
  // The gate. Runs before every dashboard route: no session, no entry; no
  // connected agent, nothing but the Agent Hub.
  beforeLoad: async ({ context, location }) => {
    const session = await context.queryClient
      .ensureQueryData({ ...meQueryOptions, revalidateIfStale: true })
      .catch((error: unknown) => {
        if (error instanceof ApiError && error.status === 401) {
          throw redirect({ to: '/sign-in' })
        }
        throw error
      })
    if (!session.agent_ready && location.pathname !== '/hub') {
      throw redirect({ to: '/hub' })
    }
  },
  component: AuthenticatedLayout,
})
