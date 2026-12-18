import { useState } from 'react'
import { Link, getRouteApi } from '@tanstack/react-router'
import { MessageSquare, Search } from 'lucide-react'
import { relativeTime } from '@/lib/format'
import { type Conversation } from '@/lib/types'
import { cn } from '@/lib/utils'
import { useActionQuery } from '@/hooks/use-action'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { Thread } from './thread'

const route = getRouteApi('/_authenticated/messages')
const REFRESH_MS = 10_000

export function MessagesPage() {
  const { member: memberId } = route.useSearch()
  return (
    <Main fixed>
      <div className='flex min-h-0 flex-1'>
        <ConversationList
          selectedId={memberId}
          className={cn(memberId !== undefined && 'max-md:hidden')}
        />
        <section
          aria-label='Conversation'
          className={cn(
            'flex min-w-0 flex-1 flex-col',
            memberId === undefined && 'max-md:hidden'
          )}
        >
          {memberId === undefined ? (
            <EmptyState
              icon={MessageSquare}
              title='Select a conversation to start messaging'
              className='m-auto [&>p]:text-base [&>p]:font-normal [&>p]:text-muted-foreground'
            />
          ) : (
            <Thread key={memberId} memberId={memberId} />
          )}
        </section>
      </div>
    </Main>
  )
}

type ListProps = {
  selectedId: number | undefined
  className?: string
}

function ConversationList({ selectedId, className }: ListProps) {
  const [search, setSearch] = useState('')
  const { data } = useActionQuery(
    'list_conversations',
    {},
    { refetchInterval: REFRESH_MS }
  )
  const needle = search.trim().toLowerCase()
  const shown = data?.conversations.filter((conversation) =>
    conversation.member.name.toLowerCase().includes(needle)
  )
  return (
    <aside
      className={cn(
        'flex w-full shrink-0 flex-col border-e md:w-80 lg:w-96',
        className
      )}
    >
      <div className='space-y-3 border-b p-4'>
        <div>
          <h1 className='text-xl font-bold tracking-tight'>Messages</h1>
          <p className='text-sm text-muted-foreground'>Your conversations</p>
        </div>
        <div className='relative'>
          <Search
            className='pointer-events-none absolute start-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground'
            aria-hidden='true'
          />
          <Input
            type='search'
            aria-label='Search conversations'
            placeholder='Search conversations…'
            className='ps-9'
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
      </div>
      <div className='min-h-0 flex-1 overflow-y-auto'>
        {!shown ? (
          <div className='space-y-2 p-4' aria-busy='true' aria-label='Loading'>
            <Skeleton className='h-14' />
            <Skeleton className='h-14' />
          </div>
        ) : shown.length === 0 ? (
          <EmptyState
            icon={MessageSquare}
            title={needle ? 'No conversation matches' : 'No conversations yet'}
            description={
              needle
                ? undefined
                : 'Connect with a member in the directory, then message them.'
            }
            className='h-full [&>p:first-of-type]:text-base [&>p:first-of-type]:font-normal'
          />
        ) : (
          <ul>
            {shown.map((conversation) => (
              <ConversationItem
                key={conversation.member.id}
                conversation={conversation}
                selected={conversation.member.id === selectedId}
              />
            ))}
          </ul>
        )}
      </div>
    </aside>
  )
}

type ItemProps = {
  conversation: Conversation
  selected: boolean
}

function ConversationItem({ conversation, selected }: ItemProps) {
  const { member, last_message: last, unread } = conversation
  return (
    <li>
      <Link
        to='/messages'
        search={{ member: member.id }}
        aria-current={selected ? 'true' : undefined}
        data-testid='conversation-item'
        className={cn(
          'flex items-start gap-3 border-b px-4 py-3 outline-none hover:bg-accent focus-visible:bg-accent',
          selected && 'bg-accent'
        )}
      >
        <span className='min-w-0 flex-1'>
          <span className='flex items-baseline justify-between gap-2'>
            <span className={cn('truncate', unread > 0 && 'font-semibold')}>
              {member.name}
            </span>
            <span className='shrink-0 text-xs text-muted-foreground'>
              {relativeTime(last.sent_at)}
            </span>
          </span>
          <span className='block truncate text-sm text-muted-foreground'>
            {last.from_you && 'You: '}
            {last.body}
          </span>
        </span>
        {unread > 0 && (
          <Badge className='rounded-full px-1.5'>
            {unread}
            <span className='sr-only'> unread</span>
          </Badge>
        )}
      </Link>
    </li>
  )
}
