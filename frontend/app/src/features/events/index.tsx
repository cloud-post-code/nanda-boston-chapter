import { useState } from 'react'
import { CalendarDays, Plus } from 'lucide-react'
import { count } from '@/lib/format'
import { useSession } from '@/context/session-context'
import { useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { CreateEventDialog } from './create-event-dialog'
import { EventCard } from './event-card'

export function EventsPage() {
  const [includePast, setIncludePast] = useState(false)
  const [creating, setCreating] = useState(false)
  // Only organisers create events; the server enforces it too.
  const isAdmin = useSession().member.role === 'admin'
  const { data } = useActionQuery('list_events', { include_past: includePast })

  return (
    <Main>
      <PageHeader
        eyebrow='Community'
        title='Events'
        description='Find a gathering, meet the chapter, and take part.'
      >
        {isAdmin && (
          <Button onClick={() => setCreating(true)}>
            <Plus aria-hidden='true' />
            Create Event
          </Button>
        )}
      </PageHeader>

      <div className='mb-4 flex flex-wrap items-center justify-between gap-3'>
        <h2 className='text-xl font-semibold'>
          {includePast ? 'All events' : 'Upcoming events'}
        </h2>
        <div className='flex items-center gap-4'>
          <div className='flex items-center gap-2'>
            <Switch
              id='include-past'
              checked={includePast}
              onCheckedChange={setIncludePast}
            />
            <Label htmlFor='include-past'>Show past events</Label>
          </div>
          <span className='text-muted-foreground' aria-live='polite'>
            {data ? count(data.total, 'event') : ''}
          </span>
        </div>
      </div>

      {!data ? (
        <CardGridSkeleton count={3} className='sm:grid-cols-1 xl:grid-cols-1' />
      ) : data.events.length === 0 ? (
        <Card>
          <EmptyState
            icon={CalendarDays}
            title={includePast ? 'No events yet' : 'No upcoming events'}
            description={
              isAdmin
                ? 'Create the first event for the chapter.'
                : 'Events from the chapter organisers appear here.'
            }
          />
        </Card>
      ) : (
        <ul className='space-y-4'>
          {data.events.map((event) => (
            <li key={event.id}>
              <EventCard event={event} />
            </li>
          ))}
        </ul>
      )}

      {isAdmin && creating && <CreateEventDialog onClose={() => setCreating(false)} />}
    </Main>
  )
}
