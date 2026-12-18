import { format } from 'date-fns'
import { Clock, ExternalLink, MapPin } from 'lucide-react'
import { formatEventWhen } from '@/lib/format'
import { type ChapterEvent, type RsvpStatus } from '@/lib/types'
import { useActionMutation } from '@/hooks/use-action'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

const RSVP_OPTIONS: { status: RsvpStatus; label: string }[] = [
  { status: 'going', label: 'Going' },
  { status: 'maybe', label: 'Maybe' },
  { status: 'not_going', label: 'Not going' },
]

export function EventCard({ event }: { event: ChapterEvent }) {
  const rsvp = useActionMutation('rsvp_event', {
    invalidates: ['list_events', 'dashboard_summary'],
  })
  const start = new Date(event.starts_at)
  const isPast = new Date(event.ends_at ?? event.starts_at) < new Date()

  return (
    <Card data-testid='event-card' className='py-5'>
      <CardContent className='flex flex-col gap-4 px-5 sm:flex-row'>
        <div
          aria-hidden='true'
          className='flex size-16 shrink-0 flex-col items-center justify-center rounded-xl bg-brand-navy text-white'
        >
          <span className='text-[0.7rem] font-semibold tracking-widest text-brand-gold uppercase'>
            {format(start, 'MMM')}
          </span>
          <span className='text-2xl leading-none font-bold'>
            {format(start, 'd')}
          </span>
        </div>
        <div className='min-w-0 flex-1 space-y-2'>
          <h3 className='flex flex-wrap items-center gap-2 text-lg font-semibold'>
            {event.title}
            {isPast && <Badge variant='secondary'>Past</Badge>}
          </h3>
          <ul className='space-y-1 text-sm text-muted-foreground'>
            <li className='flex items-center gap-1.5'>
              <Clock className='size-4 shrink-0' aria-hidden='true' />
              {formatEventWhen(event.starts_at, event.ends_at)}
            </li>
            {event.location && (
              <li className='flex items-center gap-1.5'>
                <MapPin className='size-4 shrink-0' aria-hidden='true' />
                {event.location}
              </li>
            )}
          </ul>
          {event.description && (
            <p className='text-sm whitespace-pre-line'>{event.description}</p>
          )}
          {event.url && (
            <a
              href={event.url}
              target='_blank'
              rel='noopener noreferrer'
              className='inline-flex items-center gap-1 rounded-sm text-sm font-medium underline-offset-4 outline-none hover:underline focus-visible:ring-[3px] focus-visible:ring-ring/50'
            >
              Event link
              <ExternalLink className='size-3.5' aria-hidden='true' />
              <span className='sr-only'>(opens in a new tab)</span>
            </a>
          )}
          <div
            role='group'
            aria-label={`Your RSVP for ${event.title}`}
            className='flex flex-wrap gap-2 pt-1'
          >
            {RSVP_OPTIONS.map((option) => {
              const chosen = event.my_rsvp === option.status
              return (
                <Button
                  key={option.status}
                  size='sm'
                  variant={chosen ? 'default' : 'outline'}
                  aria-pressed={chosen}
                  disabled={rsvp.isPending}
                  onClick={() =>
                    rsvp.mutate({ event_id: event.id, status: option.status })
                  }
                >
                  {option.label}
                  <span className='tabular-nums opacity-70'>
                    {event.rsvp_counts[option.status] ?? 0}
                  </span>
                </Button>
              )
            })}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
