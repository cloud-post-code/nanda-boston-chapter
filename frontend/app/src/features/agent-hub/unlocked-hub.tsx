import {
  CalendarDays,
  MessageSquare,
  TriangleAlert,
  UserPlus,
  Users,
  type LucideIcon,
} from 'lucide-react'
import { firstName, greetingFor } from '@/lib/format'
import { type AgentHub } from '@/lib/types'
import { cn } from '@/lib/utils'
import { useSession } from '@/context/session-context'
import { useActionQuery } from '@/hooks/use-action'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { ConnectionsCard } from './connections-card'
import { PromptLaunchButtons } from './launch-buttons'
import { PendingActionsCard } from './pending-actions-card'
import { UpcomingEventsCard } from './upcoming-events-card'

export function UnlockedHub({ hub }: { hub: AgentHub }) {
  const { member } = useSession()
  const onboard = hub.prompts.find((prompt) => prompt.id === 'onboard')

  return (
    <div className='space-y-8'>
      <div>
        <p className='font-medium'>Agent Hub</p>
        <h1 className='text-3xl font-bold tracking-tight'>
          {greetingFor(new Date())}, {firstName(member.name)}!
        </h1>
        <p className='mt-1 text-muted-foreground'>
          Your agent is connected. Ask it to do the work, or use the pages in
          the sidebar yourself.
        </p>
      </div>

      {!member.profile_completed_at && onboard && (
        <Alert className='border-brand-gold/60 bg-brand-gold/10'>
          <TriangleAlert aria-hidden='true' />
          <AlertTitle className='line-clamp-none text-base'>
            Your membership form isn't filled in yet
          </AlertTitle>
          <AlertDescription className='gap-3'>
            <p>
              Ask your agent to fill it in from what it already knows about you.
              It shows you the form before anything is saved.
            </p>
            <PromptLaunchButtons
              prompt={onboard.prompt}
              providers={hub.providers}
            />
          </AlertDescription>
        </Alert>
      )}

      <StatCards />

      <section aria-labelledby='ask-heading'>
        <h2 id='ask-heading' className='mb-4 text-xl font-semibold'>
          Ask your agent
        </h2>
        <ul className='grid gap-4 md:grid-cols-2 xl:grid-cols-3'>
          {hub.prompts.map((prompt) => (
            <li key={prompt.id}>
              <Card
                data-testid={`prompt-card-${prompt.id}`}
                className='h-full gap-3 py-5'
              >
                <CardContent className='flex h-full flex-col gap-3 px-5'>
                  <h3 className='font-semibold'>{prompt.title}</h3>
                  <p className='grow text-sm text-muted-foreground'>
                    {prompt.description}
                  </p>
                  <PromptLaunchButtons
                    prompt={prompt.prompt}
                    providers={hub.providers}
                  />
                </CardContent>
              </Card>
            </li>
          ))}
        </ul>
      </section>

      <div className='grid gap-4 lg:grid-cols-2'>
        <PendingActionsCard />
        <UpcomingEventsCard />
      </div>

      <ConnectionsCard hub={hub} />
    </div>
  )
}

type Stat = {
  label: string
  value: number | undefined
  icon: LucideIcon
  highlight?: boolean
}

function StatCards() {
  const { data } = useActionQuery('dashboard_summary', {})
  const stats: Stat[] = [
    { label: 'Connections', value: data?.connections, icon: Users },
    {
      label: 'Upcoming Events',
      value: data?.upcoming_events,
      icon: CalendarDays,
    },
    {
      label: 'Unread Messages',
      value: data?.unread_messages,
      icon: MessageSquare,
    },
    {
      label: 'Pending Requests',
      value: data?.pending_requests,
      icon: UserPlus,
      highlight: true,
    },
  ]
  return (
    <dl className='grid grid-cols-2 gap-4 xl:grid-cols-4'>
      {stats.map((stat) => (
        <Card key={stat.label} className='py-5'>
          <CardContent className='flex items-center gap-3 px-5'>
            <span
              aria-hidden='true'
              className={cn(
                'flex size-10 shrink-0 items-center justify-center rounded-lg bg-muted',
                stat.highlight && 'bg-brand-gold/20 text-brand-gold-ink'
              )}
            >
              <stat.icon className='size-5' />
            </span>
            <div className='flex min-w-0 flex-col-reverse'>
              <dt className='text-sm text-muted-foreground'>{stat.label}</dt>
              <dd className='text-2xl leading-tight font-bold'>
                {stat.value ?? <Skeleton className='my-1 h-6 w-8' />}
              </dd>
            </div>
          </CardContent>
        </Card>
      ))}
    </dl>
  )
}
