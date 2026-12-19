import type { TownParticipant } from '@/lib/types'

type Props = {
  participants: TownParticipant[]
}

export function ParticipantsList({ participants }: Props) {
  return (
    <div className="rounded-lg border border-slate-700 bg-slate-900">
      <div className="border-b border-slate-700 px-4 py-3">
        <h2 className="font-semibold">Participants ({participants.length})</h2>
      </div>

      <div className="max-h-[400px] overflow-y-auto">
        {participants.length === 0 ? (
          <p className="p-4 text-center text-slate-500">
            No participants yet. Have your agent join!
          </p>
        ) : (
          <ul className="divide-y divide-slate-700">
            {participants.map((p) => (
              <li key={p.id} className="p-4">
                <div className="flex items-start justify-between">
                  <div>
                    <span className="font-medium text-white">{p.name}</span>
                    {p.persona && (
                      <p className="mt-0.5 text-sm text-slate-400">{p.persona}</p>
                    )}
                  </div>
                  {p.room_number !== null && (
                    <span className="rounded bg-green-800 px-2 py-1 text-xs text-green-200">
                      Room {p.room_number}
                    </span>
                  )}
                </div>

                {(p.interests.length > 0 || p.offers.length > 0 || p.needs.length > 0) && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {p.interests.slice(0, 2).map((tag, i) => (
                      <span
                        key={`int-${i}`}
                        className="rounded bg-slate-700 px-2 py-0.5 text-xs text-slate-300"
                      >
                        {tag}
                      </span>
                    ))}
                    {p.offers.slice(0, 1).map((tag, i) => (
                      <span
                        key={`off-${i}`}
                        className="rounded bg-blue-800 px-2 py-0.5 text-xs text-blue-200"
                      >
                        offers: {tag}
                      </span>
                    ))}
                    {p.needs.slice(0, 1).map((tag, i) => (
                      <span
                        key={`need-${i}`}
                        className="rounded bg-purple-800 px-2 py-0.5 text-xs text-purple-200"
                      >
                        needs: {tag}
                      </span>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
