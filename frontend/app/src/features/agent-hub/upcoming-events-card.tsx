import { Link } from '@tanstack/react-router'
import { ArrowRight, CalendarDays } from 'lucide-react'
import { formatEventWhen } from '@/lib/format'
import { useActionQuery } from '@/hooks/use-action'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'

export function UpcomingEventsCard() {
  const { data } = useActionQuery('list_events', {})
  const events = data?.events.slice(0, 3)
  return (
    <Card>
      <CardHeader className='flex flex-row items-center justify-between'>
        <CardTitle className='flex items-center gap-2 text-lg'>
          <CalendarDays className='size-5' aria-hidden='true' />
          <h2>Upcoming events</h2>
        </CardTitle>
        <Link
          to='/events'
          className='rounded-sm text-sm font-medium underline-offset-4 outline-none hover:underline focus-visible:ring-[3px] focus-visible:ring-ring/50'
        >
          View all
          <ArrowRight className='ms-1 inline size-4' aria-hidden='true' />
        </Link>
      </CardHeader>
      <CardContent>
        {!events ? (
          <Skeleton className='h-16' />
        ) : events.length === 0 ? (
          <p className='py-6 text-center text-muted-foreground'>
            No upcoming events
          </p>
        ) : (
          <ul className='divide-y'>
            {events.map((event) => (
              <li key={event.id} className='py-3 first:pt-0 last:pb-0'>
                <p className='font-medium'>{event.title}</p>
                <p className='text-sm text-muted-foreground'>
                  {formatEventWhen(event.starts_at, event.ends_at)}
                  {event.location && ` · ${event.location}`}
                </p>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}
