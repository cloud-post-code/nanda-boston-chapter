import { Link } from '@tanstack/react-router'
import { Bell } from 'lucide-react'
import { count } from '@/lib/format'
import { type Inbox, type Introduction } from '@/lib/types'
import { useActionMutation, useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'

/** Introduction requests to answer and unread messages. */
export function PendingActionsCard() {
  const { data: inbox } = useActionQuery('check_inbox', {})
  return (
    <Card>
      <CardHeader>
        <CardTitle className='flex items-center gap-2 text-lg'>
          <Bell className='size-5 text-destructive' aria-hidden='true' />
          <h2>Pending actions</h2>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {!inbox ? (
          <Skeleton className='h-16' />
        ) : inbox.nothing_waiting ? (
          <p className='py-6 text-center text-muted-foreground'>
            No pending actions
          </p>
        ) : (
          <ul className='divide-y'>
            {inbox.introduction_requests.map((request) => (
              <IntroductionRequest
                key={request.connection_id}
                request={request}
              />
            ))}
            {unreadBySender(inbox).map((thread) => (
              <li key={thread.memberId} className='py-3 first:pt-0 last:pb-0'>
                <Link
                  to='/messages'
                  search={{ member: thread.memberId }}
                  className='block rounded-sm outline-none hover:underline focus-visible:ring-[3px] focus-visible:ring-ring/50'
                >
                  <span className='font-medium'>
                    {count(thread.unread, 'unread message')} from {thread.name}
                  </span>
                  <span className='block truncate text-sm text-muted-foreground'>
                    {thread.latest}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}

function unreadBySender(inbox: Inbox) {
  const threads = new Map<
    number,
    { memberId: number; name: string; unread: number; latest: string }
  >()
  for (const message of inbox.unread_messages) {
    const thread = threads.get(message.from.id)
    if (thread) {
      thread.unread += 1
      thread.latest = message.body
    } else {
      threads.set(message.from.id, {
        memberId: message.from.id,
        name: message.from.name,
        unread: 1,
        latest: message.body,
      })
    }
  }
  return [...threads.values()]
}

function IntroductionRequest({ request }: { request: Introduction }) {
  const respond = useActionMutation('respond_to_introduction', {
    invalidates: [
      'check_inbox',
      'dashboard_summary',
      'list_connections',
      'list_members',
    ],
  })
  const { member } = request
  const answer = (accept: boolean) =>
    respond.mutate({ connection_id: request.connection_id, accept })
  return (
    <li
      data-testid='introduction-request'
      className='space-y-2 py-3 first:pt-0 last:pb-0'
    >
      <p>
        <span className='font-medium'>{member.name}</span> asks for an
        introduction
        {member.headline && (
          <span className='block text-sm text-muted-foreground'>
            {member.headline}
            {member.organisation && `, ${member.organisation}`}
          </span>
        )}
      </p>
      {request.note && (
        <blockquote className='border-s-2 ps-3 text-sm text-muted-foreground'>
          {request.note}
        </blockquote>
      )}
      <div className='flex gap-2'>
        <Button
          size='sm'
          disabled={respond.isPending}
          onClick={() => answer(true)}
        >
          Accept
        </Button>
        <Button
          size='sm'
          variant='outline'
          disabled={respond.isPending}
          onClick={() => answer(false)}
        >
          Decline
        </Button>
      </div>
    </li>
  )
}
