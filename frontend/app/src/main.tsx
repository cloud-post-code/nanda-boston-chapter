import { StrictMode } from 'react'
import ReactDOM from 'react-dom/client'
import {
  MutationCache,
  QueryCache,
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import { RouterProvider, createRouter } from '@tanstack/react-router'
import { toast } from 'sonner'
import { ApiError, onApiError } from '@/lib/api'
import { type Session } from '@/lib/types'
import { hubQueryOptions } from '@/hooks/use-agent-hub'
import { meQueryOptions } from '@/hooks/use-session'
import { ThemeProvider } from './context/theme-provider'
import { routeTree } from './routeTree.gen'
import './styles/index.css'

/** Errors the global handler answers by navigating; no toast needed. */
function isHandledByNavigation(error: unknown) {
  return (
    error instanceof ApiError &&
    (error.status === 401 || error.code === 'agent_required')
  )
}

function toastError(error: unknown) {
  if (isHandledByNavigation(error)) return
  const message =
    error instanceof Error ? error.message : 'Something went wrong.'
  // One toast per message: a polled query that keeps failing must not stack.
  toast.error(message, { id: message })
}

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: (failureCount, error) =>
        !(error instanceof ApiError && error.status !== 0) && failureCount < 2,
      refetchOnWindowFocus: import.meta.env.PROD,
      staleTime: 10_000,
    },
  },
  queryCache: new QueryCache({ onError: toastError }),
  mutationCache: new MutationCache({
    onError: (error, _variables, _context, mutation) => {
      if (!mutation.meta?.silent) toastError(error)
    },
  }),
})

const router = createRouter({
  routeTree,
  context: { queryClient },
  defaultPreload: 'intent',
  defaultPreloadStaleTime: 0,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

const AUTH_PAGES = ['/sign-in', '/sign-up']

// The one place that reacts to "not signed in" and "no agent connected",
// whichever request discovers it.
onApiError((error) => {
  const { pathname } = router.state.location
  if (error.status === 401) {
    if (AUTH_PAGES.includes(pathname)) return
    void router.navigate({ to: '/sign-in' }).then(() => {
      queryClient.removeQueries({ queryKey: meQueryOptions.queryKey })
    })
    return
  }
  if (error.status === 403 && error.code === 'agent_required') {
    queryClient.setQueryData<Session>(meQueryOptions.queryKey, (session) =>
      session ? { ...session, agent_ready: false } : session
    )
    void queryClient.invalidateQueries({ queryKey: hubQueryOptions.queryKey })
    if (pathname !== '/hub') void router.navigate({ to: '/hub' })
  }
})

const rootElement = document.getElementById('root')!
if (!rootElement.innerHTML) {
  ReactDOM.createRoot(rootElement).render(
    <StrictMode>
      <QueryClientProvider client={queryClient}>
        <ThemeProvider>
          <RouterProvider router={router} />
        </ThemeProvider>
      </QueryClientProvider>
    </StrictMode>
  )
}
