import {
  queryOptions,
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'
import { createConnection, getAgentHub, revokeConnection } from '@/lib/api'
import { meQueryOptions } from './use-session'

export const hubQueryOptions = queryOptions({
  queryKey: ['agent-hub'] as const,
  queryFn: getAgentHub,
})

export function useAgentHub(pollMs?: number) {
  return useQuery({ ...hubQueryOptions, refetchInterval: pollMs ?? false })
}

export function useCreateConnection() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: createConnection,
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: hubQueryOptions.queryKey }),
  })
}

export function useRevokeConnection() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: revokeConnection,
    onSuccess: () =>
      Promise.all([
        queryClient.invalidateQueries({ queryKey: hubQueryOptions.queryKey }),
        queryClient.invalidateQueries({ queryKey: meQueryOptions.queryKey }),
      ]),
  })
}
