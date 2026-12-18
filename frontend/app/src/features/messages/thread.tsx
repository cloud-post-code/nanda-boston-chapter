import { useEffect, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link } from '@tanstack/react-router'
import { ArrowLeft, Bot, Send } from 'lucide-react'
import { formatDateTime } from '@/lib/format'
import { type Message, type Thread as ThreadData } from '@/lib/types'
import { cn } from '@/lib/utils'
import {
  actionKey,
  useActionMutation,
  useActionQuery,
} from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'

const REFRESH_MS = 10_000

/** Reading a thread marks it read on the server; refresh the unread counts. */
function useRefreshUnread(thread: ThreadData | undefined) {
  const queryClient = useQueryClient()
  const hadUnread = thread?.messages.some((m) => !m.from_you && !m.read)
  useEffect(() => {
    if (!hadUnread) return
    for (const action of [
      'list_conversations',
      'check_inbox',
      'dashboard_summary',
    ] as const) {
      void queryClient.invalidateQueries({ queryKey: actionKey(action) })
    }
  }, [hadUnread, queryClient])
}

export function Thread({ memberId }: { memberId: number }) {
  const { data: thread } = useActionQuery(
    'get_conversation',
    { member_id: memberId },
    { refetchInterval: REFRESH_MS }
  )
  useRefreshUnread(thread)

  const bottom = useRef<HTMLDivElement>(null)
  const messageCount = thread?.messages.length ?? 0
  useEffect(() => {
    bottom.current?.scrollIntoView({ block: 'end' })
  }, [messageCount])

  return (
    <>
      <header className='flex items-center gap-3 border-b px-4 py-3'>
        <Button asChild variant='ghost' size='icon' className='md:hidden'>
          <Link to='/messages'>
            <ArrowLeft aria-hidden='true' />
            <span className='sr-only'>Back to conversations</span>
          </Link>
        </Button>
        {thread ? (
          <div className='min-w-0'>
            <h2 className='truncate font-semibold'>{thread.member.name}</h2>
            <p className='truncate text-sm text-muted-foreground'>
              {[thread.member.headline, thread.member.organisation]
                .filter(Boolean)
                .join(' · ')}
            </p>
          </div>
        ) : (
          <Skeleton className='h-10 w-48' />
        )}
      </header>

      <div
        role='log'
        aria-label='Messages'
        className='min-h-0 flex-1 space-y-3 overflow-y-auto p-4'
      >
        {!thread ? (
          <Skeleton className='h-12 w-2/3' />
        ) : thread.messages.length === 0 ? (
          <p className='py-10 text-center text-muted-foreground'>
            No messages yet.
          </p>
        ) : (
          thread.messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))
        )}
        <div ref={bottom} />
      </div>

      {thread &&
        (thread.can_reply ? (
          <Composer memberId={memberId} name={thread.member.name} />
        ) : (
          <p
            data-testid='cannot-reply'
            className='border-t bg-muted/40 px-4 py-3 text-sm text-muted-foreground'
          >
            You can message {thread.member.name} once an introduction between
            you is accepted. Ask for one from the{' '}
            <Link to='/members' className='font-medium underline'>
              member directory
            </Link>
            .
          </p>
        ))}
    </>
  )
}

function MessageBubble({ message }: { message: Message }) {
  return (
    <div
      data-testid='message'
      className={cn('flex flex-col', message.from_you && 'items-end')}
    >
      <div
        className={cn(
          'max-w-[85%] rounded-2xl px-3.5 py-2 text-sm break-words whitespace-pre-wrap sm:max-w-[70%]',
          message.from_you
            ? 'rounded-ee-sm bg-primary text-primary-foreground'
            : 'rounded-es-sm bg-muted'
        )}
      >
        <span className='sr-only'>{message.from_you ? 'You: ' : 'Them: '}</span>
        {message.body}
      </div>
      <p className='mt-1 flex items-center gap-1.5 text-xs text-muted-foreground'>
        <time dateTime={message.sent_at}>
          {formatDateTime(message.sent_at)}
        </time>
        {message.via_agent && (
          <span
            data-testid='via-agent'
            className='inline-flex items-center gap-1 rounded-full border px-1.5 py-px'
          >
            <Bot className='size-3' aria-hidden='true' />
            via agent
          </span>
        )}
      </p>
    </div>
  )
}

function Composer({ memberId, name }: { memberId: number; name: string }) {
  const [body, setBody] = useState('')
  const send = useActionMutation('send_message', {
    invalidates: ['get_conversation', 'list_conversations'],
    onSuccess: () => setBody(''),
  })
  const text = body.trim()
  const submit = () => {
    if (text && !send.isPending) {
      send.mutate({ member_id: memberId, body: text })
    }
  }
  return (
    <form
      className='flex items-end gap-2 border-t p-3'
      onSubmit={(event) => {
        event.preventDefault()
        submit()
      }}
    >
      <Textarea
        aria-label={`Message ${name}`}
        placeholder='Write a message…'
        rows={1}
        className='max-h-40 min-h-10 resize-none'
        value={body}
        onChange={(event) => setBody(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault()
            submit()
          }
        }}
      />
      <Button type='submit' disabled={!text || send.isPending}>
        <Send aria-hidden='true' />
        Send
      </Button>
    </form>
  )
}
