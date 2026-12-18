import { createContext, useContext } from 'react'
import { type Session } from '@/lib/types'

const SessionContext = createContext<Session | null>(null)

export const SessionProvider = SessionContext.Provider

/** The signed-in member, for anything rendered inside the dashboard shell. */
// eslint-disable-next-line react-refresh/only-export-components -- hook belongs with its provider
export function useSession(): Session {
  const session = useContext(SessionContext)
  if (!session) throw new Error('useSession needs the dashboard shell')
  return session
}
