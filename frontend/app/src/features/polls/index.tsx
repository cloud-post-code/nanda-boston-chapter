import { useState } from 'react'
import { ListChecks, Plus } from 'lucide-react'
import { useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { NewPollDialog } from './new-poll-dialog'
import { PollCard } from './poll-card'

export function PollsPage() {
  const [creating, setCreating] = useState(false)
  const { data } = useActionQuery('list_polls', {})

  return (
    <Main className='max-w-4xl'>
      <PageHeader
        title='Community polls'
        description='Share your view and see what the chapter thinks.'
      >
        <Button onClick={() => setCreating(true)}>
          <Plus aria-hidden='true' />
          New Poll
        </Button>
      </PageHeader>

      {!data ? (
        <CardGridSkeleton count={2} className='sm:grid-cols-1 xl:grid-cols-1' />
      ) : data.polls.length === 0 ? (
        <EmptyState
          icon={ListChecks}
          title='No polls yet'
          description='Create the first poll to hear from the chapter.'
          className='rounded-xl border border-dashed'
        >
          <Button onClick={() => setCreating(true)}>
            <Plus aria-hidden='true' />
            Create First Poll
          </Button>
        </EmptyState>
      ) : (
        <ul className='space-y-4'>
          {data.polls.map((poll) => (
            <li key={poll.id}>
              <PollCard poll={poll} />
            </li>
          ))}
        </ul>
      )}

      {creating && <NewPollDialog onClose={() => setCreating(false)} />}
    </Main>
  )
}
