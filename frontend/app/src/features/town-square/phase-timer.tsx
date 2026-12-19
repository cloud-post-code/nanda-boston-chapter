import { useState, useEffect } from 'react'

type Props = {
  deadline: string
  phase: string
}

export function PhaseTimer({ deadline, phase }: Props) {
  const [timeLeft, setTimeLeft] = useState('')

  useEffect(() => {
    function updateTimer() {
      const now = Date.now()
      const end = new Date(deadline).getTime()
      const diff = end - now

      if (diff <= 0) {
        setTimeLeft('0:00')
        return
      }

      const minutes = Math.floor(diff / 60000)
      const seconds = Math.floor((diff % 60000) / 1000)
      setTimeLeft(`${minutes}:${seconds.toString().padStart(2, '0')}`)
    }

    updateTimer()
    const interval = setInterval(updateTimer, 1000)
    return () => clearInterval(interval)
  }, [deadline])

  const phaseLabels: Record<string, string> = {
    intro: 'Intros end in',
    negotiate: 'Negotiation ends in',
    nudge: 'Final matching in',
  }

  const label = phaseLabels[phase] || 'Time left'

  return (
    <div className="flex items-center gap-2 rounded-lg bg-slate-800 px-4 py-2">
      <span className="text-sm text-slate-400">{label}</span>
      <span className="font-mono text-lg font-bold text-white">{timeLeft}</span>
    </div>
  )
}
