import { useSession } from '@/context/session-context'
import { useAgentHub } from '@/hooks/use-agent-hub'
import { Skeleton } from '@/components/ui/skeleton'
import { Main } from '@/components/layout/main'
import { LockedHub } from './locked-hub'
import { UnlockedHub } from './unlocked-hub'

/** The home page. Locked until the member's agent makes its first call. */
export function AgentHubPage() {
  const { agent_ready: agentReady } = useSession()
  const { data: hub } = useAgentHub()

  return (
    <Main>
      {!hub ? (
        <div className='space-y-4' aria-busy='true' aria-label='Loading'>
          <Skeleton className='h-10 w-72' />
          <Skeleton className='h-5 w-96 max-w-full' />
          <Skeleton className='h-64 rounded-xl' />
        </div>
      ) : agentReady ? (
        <UnlockedHub hub={hub} />
      ) : (
        <LockedHub hub={hub} />
      )}
    </Main>
  )
}
