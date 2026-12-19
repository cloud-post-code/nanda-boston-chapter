import type { TownRoom } from '@/lib/types'

type Props = {
  rooms: TownRoom[]
  phase: string
}

export function RoomsGrid({ rooms, phase }: Props) {
  const isLocked = phase === 'locked'

  return (
    <div className="rounded-lg border border-slate-700 bg-slate-900">
      <div className="border-b border-slate-700 px-4 py-3">
        <h2 className="font-semibold">Breakout Rooms</h2>
        <p className="text-sm text-slate-400">
          {isLocked
            ? 'Rooms are finalized. Find your room below.'
            : 'Watch rooms fill up in real time'}
        </p>
      </div>

      <div className="grid gap-2 p-4 sm:grid-cols-2">
        {rooms.map((room) => (
          <div
            key={room.room_number}
            className={`rounded-lg border p-3 ${
              room.is_full
                ? 'border-green-700 bg-green-900/20'
                : room.occupants.length > 0
                  ? 'border-blue-700 bg-blue-900/20'
                  : 'border-slate-700 bg-slate-800'
            }`}
          >
            <div className="mb-2 flex items-center justify-between">
              <span className="font-medium">Room {room.room_number}</span>
              <span className="text-sm text-slate-400">
                {room.occupants.length}/{room.max_size}
              </span>
            </div>

            {room.occupants.length > 0 ? (
              <ul className="space-y-1 text-sm">
                {room.occupants.map((occupant) => (
                  <li key={occupant.id} className="text-slate-300">
                    {occupant.name}
                    {occupant.reason && (
                      <span className="ml-2 text-xs text-slate-500">
                        ({occupant.reason})
                      </span>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-500">Empty</p>
            )}

            {isLocked && room.meet_link && room.occupants.length > 0 && (
              <a
                href={room.meet_link}
                target="_blank"
                rel="noopener noreferrer"
                className="mt-3 block rounded bg-blue-600 px-3 py-2 text-center text-sm font-medium hover:bg-blue-700"
              >
                Join Google Meet
              </a>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
