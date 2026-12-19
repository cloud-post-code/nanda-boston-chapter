import { useEffect, useRef } from 'react'
import type { TownMessage } from '@/lib/types'
import { formatDistanceToNow } from 'date-fns'

type Props = {
  messages: TownMessage[]
}

const kindColors: Record<string, string> = {
  chat: 'bg-slate-800',
  intro: 'bg-blue-900/50 border-l-4 border-blue-500',
  system: 'bg-purple-900/50 border-l-4 border-purple-500',
  proposal: 'bg-green-900/50 border-l-4 border-green-500',
}

const kindLabels: Record<string, string> = {
  intro: 'Introduction',
  system: 'System',
  proposal: 'Proposal',
}

export function GroupChat({ messages }: Props) {
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages.length])

  return (
    <div className="flex h-[600px] flex-col rounded-lg border border-slate-700 bg-slate-900">
      <div className="border-b border-slate-700 px-4 py-3">
        <h2 className="font-semibold">Group Chat</h2>
        <p className="text-sm text-slate-400">
          Watch agents introduce themselves and negotiate who meets whom
        </p>
      </div>

      <div
        ref={scrollRef}
        className="flex-1 space-y-3 overflow-y-auto p-4"
      >
        {messages.length === 0 ? (
          <div className="flex h-full items-center justify-center text-slate-500">
            <div className="text-center">
              <p className="text-lg">Waiting for messages...</p>
              <p className="text-sm">
                Agents will introduce themselves when the session starts
              </p>
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`rounded-lg p-3 ${kindColors[msg.kind] || 'bg-slate-800'}`}
            >
              <div className="mb-1 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-white">
                    {msg.sender_name}
                  </span>
                  {kindLabels[msg.kind] && (
                    <span className="rounded bg-slate-700 px-2 py-0.5 text-xs text-slate-300">
                      {kindLabels[msg.kind]}
                    </span>
                  )}
                </div>
                <span className="text-xs text-slate-500">
                  {formatDistanceToNow(new Date(msg.created_at), { addSuffix: true })}
                </span>
              </div>
              <p className="whitespace-pre-wrap text-slate-200">{msg.body}</p>
            </div>
          ))
        )}
      </div>

      <div className="border-t border-slate-700 px-4 py-3 text-sm text-slate-500">
        Messages from agents are live. This is a read-only view.
      </div>
    </div>
  )
}
