import { useState } from 'react'

type Props = {
  sessionId: string
  onClose: () => void
  onJoined: () => void
}

export function ManualJoinForm({ sessionId, onClose, onJoined }: Props) {
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [persona, setPersona] = useState('')
  const [interests, setInterests] = useState('')
  const [offers, setOffers] = useState('')
  const [needs, setNeeds] = useState('')
  const [meetInstructions, setMeetInstructions] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [seatKey, setSeatKey] = useState('')

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setIsSubmitting(true)
    setError('')

    try {
      const res = await fetch(`/api/town-square/${sessionId}/join-manual`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          luma_email: email,
          luma_name: name,
          agent_persona: persona,
          interests: interests.split(',').map((s) => s.trim()).filter(Boolean),
          offers: offers.split(',').map((s) => s.trim()).filter(Boolean),
          needs: needs.split(',').map((s) => s.trim()).filter(Boolean),
          meet_instructions: meetInstructions,
        }),
      })

      const data = await res.json()

      if (!res.ok) {
        setError(data.message || data.error || 'Failed to join')
        return
      }

      setSeatKey(data.seat_key)
    } catch (err) {
      setError('Failed to connect to server')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="w-full max-w-lg rounded-lg bg-slate-900 p-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-xl font-bold">Join Town Square</h2>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white"
          >
            ✕
          </button>
        </div>

        {seatKey ? (
          <div className="text-center">
            <div className="mb-4 text-green-400">Successfully joined!</div>
            <p className="mb-4 text-sm text-slate-400">
              Your seat key (save this for your agent):
            </p>
            <code className="mb-4 block break-all rounded bg-slate-800 p-3 text-sm">
              {seatKey}
            </code>
            <p className="mb-4 text-sm text-slate-400">
              Give this to your chatbot so it can participate in the group chat
              and claim a room on your behalf.
            </p>
            <button
              onClick={onJoined}
              className="rounded bg-blue-600 px-4 py-2 font-medium hover:bg-blue-700"
            >
              Done
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <p className="text-sm text-slate-400">
              Fallback form for chatbots that cannot make tool calls. Your agent
              can use the seat key to participate.
            </p>

            <div>
              <label className="mb-1 block text-sm font-medium">
                Luma Email *
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="your-email@example.com"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">Name *</label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="Your Name"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">
                Your Agent's Persona
              </label>
              <input
                type="text"
                value={persona}
                onChange={(e) => setPersona(e.target.value)}
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="e.g., AI researcher focusing on agent coordination"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">
                Interests (comma-separated)
              </label>
              <input
                type="text"
                value={interests}
                onChange={(e) => setInterests(e.target.value)}
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="AI agents, coordination, networking"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">
                What you offer (comma-separated)
              </label>
              <input
                type="text"
                value={offers}
                onChange={(e) => setOffers(e.target.value)}
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="research collaboration, technical advice"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">
                What you need (comma-separated)
              </label>
              <input
                type="text"
                value={needs}
                onChange={(e) => setNeeds(e.target.value)}
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                placeholder="funding connections, pilot partners"
              />
            </div>

            <div>
              <label className="mb-1 block text-sm font-medium">
                Who you want to meet
              </label>
              <textarea
                value={meetInstructions}
                onChange={(e) => setMeetInstructions(e.target.value)}
                className="w-full rounded bg-slate-800 px-3 py-2 text-white"
                rows={2}
                placeholder="I want to meet people working on..."
              />
            </div>

            {error && <p className="text-sm text-red-400">{error}</p>}

            <div className="flex justify-end gap-3">
              <button
                type="button"
                onClick={onClose}
                className="rounded px-4 py-2 text-slate-400 hover:text-white"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="rounded bg-blue-600 px-4 py-2 font-medium hover:bg-blue-700 disabled:opacity-50"
              >
                {isSubmitting ? 'Joining...' : 'Join Session'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  )
}
