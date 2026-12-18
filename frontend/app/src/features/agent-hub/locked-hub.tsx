import { type AgentHub } from '@/lib/types'
import { ConnectFlow } from './connect-flow'

export function LockedHub({ hub }: { hub: AgentHub }) {
  return (
    <div className='mx-auto max-w-3xl'>
      <p className='mb-1 text-xs font-semibold tracking-[0.2em] text-brand-gold-ink uppercase'>
        One step before you start
      </p>
      <h1 className='text-3xl font-bold tracking-tight'>Connect your agent</h1>
      <p className='mt-2 mb-8 text-muted-foreground'>
        This chapter is used through your own AI agent: connect it once and it
        fills in your membership for you.
      </p>
      <ConnectFlow hub={hub} mode='gate' />
    </div>
  )
}
