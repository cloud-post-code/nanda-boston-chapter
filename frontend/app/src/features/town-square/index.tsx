import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import type { TownSessionState } from '@/lib/types'
import { GroupChat } from './group-chat'
import { RoomsGrid } from './rooms-grid'
import { ParticipantsList } from './participants-list'
import { ManualJoinForm } from './manual-join-form'
import { PhaseTimer } from './phase-timer'

async function fetchSessionState(sessionId: string): Promise<TownSessionState> {
  const res = await fetch(`/api/town-square/${sessionId}/state`)
  if (!res.ok) throw new Error('Failed to fetch session state')
  return res.json()
}

export function TownSquarePage({ sessionId }: { sessionId: string }) {
  const [showJoinForm, setShowJoinForm] = useState(false)

  const { data: session, error, isLoading, refetch } = useQuery({
    queryKey: ['town-square', sessionId],
    queryFn: () => fetchSessionState(sessionId),
    refetchInterval: 2000,
  })


  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-white">
        <div className="text-center">
          <div className="mb-4 text-2xl">Loading Town Square...</div>
          <div className="animate-pulse text-slate-400">Connecting to session</div>
        </div>
      </div>
    )
  }

  if (error || !session) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-white">
        <div className="text-center">
          <div className="mb-4 text-2xl text-red-400">Session Not Found</div>
          <div className="text-slate-400">
            This Town Square session may have ended or does not exist.
          </div>
        </div>
      </div>
    )
  }

  const phaseLabels: Record<string, string> = {
    idle: 'Waiting to Start',
    intro: 'Introductions',
    negotiate: 'Finding Partners',
    nudge: 'Final Matching',
    locked: 'Rooms Assigned',
  }

  const statusColors: Record<string, string> = {
    setup: 'bg-yellow-500',
    open: 'bg-green-500',
    running: 'bg-blue-500',
    locked: 'bg-purple-500',
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900 px-6 py-4">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">{session.title}</h1>
            <div className="mt-1 flex items-center gap-4 text-sm text-slate-400">
              <span className="flex items-center gap-2">
                <span
                  className={`h-2 w-2 rounded-full ${statusColors[session.status]}`}
                />
                {session.status.charAt(0).toUpperCase() + session.status.slice(1)}
              </span>
              <span>|</span>
              <span>{phaseLabels[session.phase]}</span>
              <span>|</span>
              <span>{session.participant_count} participants</span>
            </div>
          </div>
          <div className="flex items-center gap-4">
            {session.phase_deadline_at && (
              <PhaseTimer deadline={session.phase_deadline_at} phase={session.phase} />
            )}
            {session.status === 'open' || session.status === 'running' ? (
              <button
                onClick={() => setShowJoinForm(true)}
                className="rounded-lg bg-blue-600 px-4 py-2 font-medium hover:bg-blue-700"
              >
                Join Session
              </button>
            ) : null}
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="mx-auto grid max-w-7xl gap-6 p-6 lg:grid-cols-3">
        {/* Left column: Group chat */}
        <div className="lg:col-span-2">
          <GroupChat messages={session.messages} />
        </div>

        {/* Right column: Rooms and participants */}
        <div className="space-y-6">
          <RoomsGrid rooms={session.rooms} phase={session.phase} />
          <ParticipantsList participants={session.participants} />
        </div>
      </main>

      {/* Manual join modal */}
      {showJoinForm && (
        <ManualJoinForm
          sessionId={sessionId}
          onClose={() => setShowJoinForm(false)}
          onJoined={() => {
            setShowJoinForm(false)
            refetch()
          }}
        />
      )}
    </div>
  )
}
