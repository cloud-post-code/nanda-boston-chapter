import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { callAction } from '@/lib/api'
import {
  type ActionInput,
  type ActionName,
  type ActionOutput,
} from '@/lib/types'

export function actionKey<K extends ActionName>(
  name: K,
  input?: ActionInput<K>
) {
  return input === undefined
    ? (['action', name] as const)
    : (['action', name, input] as const)
}

type QueryExtras = {
  enabled?: boolean
  refetchInterval?: number
}

/** Read a chapter action. The dashboard and agents share these actions. */
export function useActionQuery<K extends ActionName>(
  name: K,
  input: ActionInput<K>,
  extras: QueryExtras = {}
) {
  return useQuery({
    queryKey: actionKey(name, input),
    queryFn: () => callAction(name, input),
    enabled: extras.enabled,
    refetchInterval: extras.refetchInterval ?? false,
  })
}

type MutationExtras<K extends ActionName> = {
  /** Read actions whose cached results this change makes stale. */
  invalidates?: ActionName[]
  onSuccess?: (result: ActionOutput<K>, input: ActionInput<K>) => void
}

/** Run a chapter action that changes something, then refresh what it touched. */
export function useActionMutation<K extends ActionName>(
  name: K,
  extras: MutationExtras<K> = {}
) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (input: ActionInput<K>) => callAction(name, input),
    onSuccess: async (result, input) => {
      await Promise.all(
        (extras.invalidates ?? []).map((action) =>
          queryClient.invalidateQueries({ queryKey: actionKey(action) })
        )
      )
      extras.onSuccess?.(result, input)
    },
  })
}
