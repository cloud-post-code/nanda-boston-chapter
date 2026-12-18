import { useState } from 'react'
import { Plus } from 'lucide-react'
import { relativeTime } from '@/lib/format'
import { type AgentConnection, type AgentHub } from '@/lib/types'
import { useRevokeConnection } from '@/hooks/use-agent-hub'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { ConfirmDialog } from '@/components/confirm-dialog'
import { ConnectFlow } from './connect-flow'

/** "Your agents": every connection, when it was last used, and Revoke. */
export function ConnectionsCard({ hub }: { hub: AgentHub }) {
  const [revoking, setRevoking] = useState<AgentConnection | null>(null)
  const revoke = useRevokeConnection()
  const activeCount = hub.connections.filter(
    (connection) => connection.status === 'active'
  ).length
  const isLastActive = revoking?.status === 'active' && activeCount === 1

  return (
    <Card>
      <CardHeader className='flex flex-row flex-wrap items-center justify-between gap-2'>
        <CardTitle className='text-lg'>
          <h2>Your agents</h2>
        </CardTitle>
        <Dialog>
          <DialogTrigger asChild>
            <Button variant='outline' size='sm'>
              <Plus aria-hidden='true' />
              Connect another agent
            </Button>
          </DialogTrigger>
          <DialogContent className='max-h-[90svh] overflow-y-auto sm:max-w-2xl'>
            <DialogHeader>
              <DialogTitle>Connect another agent</DialogTitle>
              <DialogDescription>
                Each agent gets its own connection, so you can revoke one
                without touching the others.
              </DialogDescription>
            </DialogHeader>
            <ConnectFlow hub={hub} mode='add' />
          </DialogContent>
        </Dialog>
      </CardHeader>
      <CardContent>
        <ul className='divide-y'>
          {hub.connections.map((connection) => (
            <ConnectionRow
              key={connection.id}
              connection={connection}
              onRevoke={() => setRevoking(connection)}
            />
          ))}
        </ul>
      </CardContent>
      <ConfirmDialog
        open={revoking !== null}
        onOpenChange={(open) => !open && setRevoking(null)}
        destructive
        isLoading={revoke.isPending}
        title={`Revoke ${revoking?.label ?? 'this connection'}?`}
        desc={
          isLastActive
            ? 'This is your only connected agent. The chapter locks again until you connect another one.'
            : 'This agent will no longer be able to act for you in the chapter.'
        }
        confirmText='Revoke'
        handleConfirm={() => {
          if (!revoking) return
          revoke.mutate(revoking.id, { onSettled: () => setRevoking(null) })
        }}
      />
    </Card>
  )
}

type RowProps = {
  connection: AgentConnection
  onRevoke: () => void
}

function ConnectionRow({ connection, onRevoke }: RowProps) {
  const isActive = connection.status === 'active'
  const details = [
    connection.agent_name && `Agent: ${connection.agent_name}`,
    connection.nanda_address &&
      `NANDA Index: ${connection.nanda_address}${connection.nanda_verified_at ? ' (verified)' : ' (not yet verified)'}`,
    connection.chapter_agent_id &&
      `Chapter agent id: ${connection.chapter_agent_id}`,
  ].filter((detail): detail is string => Boolean(detail))
  return (
    <li
      data-testid='connection-row'
      className='flex flex-wrap items-center justify-between gap-3 py-3 first:pt-0 last:pb-0'
    >
      <div className='min-w-0 space-y-1'>
        <p className='flex flex-wrap items-center gap-2'>
          <span className='font-medium'>{connection.label}</span>
          <Badge variant='outline'>{connection.platform}</Badge>
          <Badge variant={isActive ? 'default' : 'secondary'}>
            {isActive ? 'Active' : 'Pending'}
          </Badge>
        </p>
        {details.map((detail) => (
          <p key={detail} className='text-sm break-all text-muted-foreground'>
            {detail}
          </p>
        ))}
        <p className='text-sm text-muted-foreground'>
          {isActive
            ? `Last seen ${relativeTime(connection.last_seen_at)}`
            : 'Waiting for its first call'}
        </p>
      </div>
      <Button variant='outline' size='sm' onClick={onRevoke}>
        Revoke
      </Button>
    </li>
  )
}
