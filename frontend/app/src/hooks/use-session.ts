import {
  queryOptions,
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'
import { useRouter } from '@tanstack/react-router'
import { getMe, signIn, signOut, signUp } from '@/lib/api'
import { type Session } from '@/lib/types'

export const meQueryOptions = queryOptions({
  queryKey: ['me'] as const,
  queryFn: getMe,
  staleTime: 15_000,
  retry: false,
})

/** The signed-in member. `pollMs` keeps asking while an agent is expected. */
export function useMe(pollMs?: number) {
  return useQuery({ ...meQueryOptions, refetchInterval: pollMs ?? false })
}

function useEnterApp() {
  const queryClient = useQueryClient()
  const router = useRouter()
  return async (session: Session) => {
    queryClient.clear()
    queryClient.setQueryData(meQueryOptions.queryKey, session)
    await router.navigate({ to: '/hub' })
  }
}

export function useSignIn() {
  const enter = useEnterApp()
  return useMutation({
    mutationFn: signIn,
    onSuccess: enter,
    meta: { silent: true },
  })
}

export function useSignUp() {
  const enter = useEnterApp()
  return useMutation({
    mutationFn: signUp,
    onSuccess: enter,
    meta: { silent: true },
  })
}

export function useSignOut() {
  const queryClient = useQueryClient()
  const router = useRouter()
  return useMutation({
    mutationFn: signOut,
    onSuccess: async () => {
      await router.navigate({ to: '/sign-in' })
      queryClient.clear()
    },
  })
}
