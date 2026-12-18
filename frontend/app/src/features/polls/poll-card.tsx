import { Check } from 'lucide-react'
import { count, formatDateTime } from '@/lib/format'
import { type Poll } from '@/lib/types'
import { cn } from '@/lib/utils'
import { useActionMutation } from '@/hooks/use-action'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'

export function PollCard({ poll }: { poll: Poll }) {
  const vote = useActionMutation('vote_poll', { invalidates: ['list_polls'] })
  const locked = poll.closed || vote.isPending

  return (
    <Card data-testid='poll-card' className='py-5'>
      <CardContent className='space-y-4 px-5'>
        <div className='flex flex-wrap items-start justify-between gap-2'>
          <h2 className='text-lg font-semibold'>{poll.question}</h2>
          {poll.closed && <Badge variant='secondary'>Closed</Badge>}
        </div>
        <ul className='space-y-2'>
          {poll.options.map((option) => {
            const mine = poll.my_vote === option.index
            const share =
              poll.total_votes > 0
                ? Math.round((option.votes / poll.total_votes) * 100)
                : 0
            return (
              <li key={option.index}>
                <button
                  type='button'
                  data-testid='poll-option'
                  aria-pressed={mine}
                  disabled={locked}
                  onClick={() =>
                    vote.mutate({
                      poll_id: poll.id,
                      option_index: option.index,
                    })
                  }
                  className={cn(
                    'relative flex w-full items-center justify-between gap-3 overflow-hidden rounded-lg border px-3 py-2.5 text-start text-sm outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50',
                    !locked && 'hover:border-foreground/40',
                    poll.closed && 'cursor-default',
                    mine && 'border-foreground font-medium'
                  )}
                >
                  <span
                    aria-hidden='true'
                    className={cn(
                      'absolute inset-y-0 start-0 bg-muted transition-[width]',
                      mine && 'bg-brand-gold/30'
                    )}
                    style={{ width: `${share}%` }}
                  />
                  <span className='relative flex min-w-0 items-center gap-2'>
                    {mine && (
                      <Check className='size-4 shrink-0' aria-hidden='true' />
                    )}
                    <span className='break-words'>{option.text}</span>
                    {mine && <span className='sr-only'>(your vote)</span>}
                  </span>
                  <span className='relative shrink-0 text-muted-foreground tabular-nums'>
                    {count(option.votes, 'vote')} · {share}%
                  </span>
                </button>
              </li>
            )
          })}
        </ul>
        <p className='text-sm text-muted-foreground'>
          {count(poll.total_votes, 'vote')}
          {poll.closes_at &&
            ` · ${poll.closed ? 'Closed' : 'Closes'} ${formatDateTime(poll.closes_at)}`}
          {!poll.closed &&
            poll.my_vote !== null &&
            ' · You can change your vote'}
        </p>
      </CardContent>
    </Card>
  )
}
