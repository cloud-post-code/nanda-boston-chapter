import { useEffect, useRef } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Outlet, useLocation, useNavigate } from '@tanstack/react-router'
import { toast } from 'sonner'
import { getCookie } from '@/lib/cookies'
import { SessionProvider } from '@/context/session-context'
import { useMe } from '@/hooks/use-session'
import { SidebarInset, SidebarProvider } from '@/components/ui/sidebar'
import { AppSidebar } from '@/components/layout/app-sidebar'
import { Header } from '@/components/layout/header'
import { pageTitles } from '@/components/layout/nav-data'
import { SkipToMain } from '@/components/skip-to-main'

/** Reacts when the agent gate opens or closes while the app is on screen. */
function useAgentGate(agentReady: boolean | undefined) {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const pathname = useLocation({ select: (location) => location.pathname })
  const previous = useRef(agentReady)

  useEffect(() => {
    const was = previous.current
    previous.current = agentReady
    if (was === false && agentReady === true) {
      toast.success('Your agent is connected. The chapter is unlocked.')
      void queryClient.invalidateQueries()
    }
  }, [agentReady, queryClient])

  // Only dashboard pages are gated: while signing out, this layout is still
  // mounted for a moment with the sign-in page's path.
  const onGatedPage = pathname !== '/hub' && pathname in pageTitles
  useEffect(() => {
    if (agentReady === false && onGatedPage) void navigate({ to: '/hub' })
  }, [agentReady, onGatedPage, navigate])
}

export function AuthenticatedLayout() {
  const { data: session } = useMe()
  useAgentGate(session?.agent_ready)
  if (!session) return null

  const defaultOpen = getCookie('sidebar_state') !== 'false'
  return (
    <SessionProvider value={session}>
      <SidebarProvider defaultOpen={defaultOpen}>
        <SkipToMain />
        <AppSidebar />
        <SidebarInset className='min-w-0'>
          <Header />
          <Outlet />
        </SidebarInset>
      </SidebarProvider>
    </SessionProvider>
  )
}
