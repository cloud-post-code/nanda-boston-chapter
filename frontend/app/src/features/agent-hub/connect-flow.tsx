import { useState } from 'react'
import { CircleCheck, ShieldAlert } from 'lucide-react'
import { relativeTime } from '@/lib/format'
import { buildLaunchUrl } from '@/lib/launch-url'
import {
  type AgentConnection,
  type AgentHub,
  type CreatedConnection,
  type Provider,
} from '@/lib/types'
import { cn } from '@/lib/utils'
import {
  useAgentHub,
  useCreateConnection,
  useRevokeConnection,
} from '@/hooks/use-agent-hub'
import { useMe } from '@/hooks/use-session'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { CopyButton } from '@/components/copy-button'
import { LaunchLink } from './launch-buttons'

const POLL_MS = 3000

type ConnectFlowProps = {
  hub: AgentHub
  /** `gate`: the locked home page. `add`: another agent for an open account. */
  mode: 'gate' | 'add'
}

/** Choose an agent, create its connection, wait for its first call. */
export function ConnectFlow({ hub, mode }: ConnectFlowProps) {
  const [providerId, setProviderId] = useState<string | null>(null)
  const [created, setCreated] = useState<CreatedConnection | null>(null)
  const createConnection = useCreateConnection()

  const provider = hub.providers.find((p) => p.id === providerId) ?? null
  const live = hub.connections.find((c) => c.id === created?.connection.id)
  const connected = live?.status === 'active'
  const olderPending = hub.connections.filter(
    (c) => c.status === 'pending' && c.id !== created?.connection.id
  )
  const waiting = !connected && (created !== null || olderPending.length > 0)

  // The gate opens on `agent_ready`; an added agent shows up in the hub list.
  useMe(waiting && mode === 'gate' ? POLL_MS : undefined)
  useAgentHub(waiting && mode === 'add' ? POLL_MS : undefined)

  function create() {
    if (!provider) return
    createConnection.mutate(
      { label: provider.name, platform: provider.id },
      { onSuccess: setCreated }
    )
  }

  return (
    <ol className='space-y-8'>
      <Step number={1} title='Choose your agent'>
        <div className='flex flex-wrap gap-2'>
          {hub.providers.map((p) => (
            <Button
              key={p.id}
              type='button'
              data-testid={`provider-${p.id}`}
              variant={p.id === providerId ? 'default' : 'outline'}
              aria-pressed={p.id === providerId}
              disabled={created !== null}
              onClick={() => setProviderId(p.id)}
            >
              {p.name}
            </Button>
          ))}
        </div>
      </Step>

      <Step number={2} title='Create your connection'>
        {created && provider ? (
          <ConnectionSecret
            provider={provider}
            created={created}
            onStartOver={() => setCreated(null)}
          />
        ) : (
          <div className='space-y-3'>
            <p className='text-sm text-muted-foreground'>
              {provider
                ? `This makes a personal link between ${provider.name} and your membership.`
                : 'Choose an agent above first.'}
            </p>
            <Button
              type='button'
              disabled={!provider || createConnection.isPending}
              onClick={create}
            >
              Create connection
            </Button>
          </div>
        )}
        <PendingConnections connections={olderPending} />
      </Step>

      <Step number={3} title='Waiting for your agent'>
        <WaitingRow waiting={waiting} connected={connected} />
      </Step>
    </ol>
  )
}

type StepProps = {
  number: number
  title: string
  children: React.ReactNode
}

function Step({ number, title, children }: StepProps) {
  return (
    <li className='grid grid-cols-[2rem_minmax(0,1fr)] gap-x-3 gap-y-3'>
      <span
        aria-hidden='true'
        className='flex size-8 items-center justify-center rounded-full bg-primary text-sm font-semibold text-primary-foreground'
      >
        {number}
      </span>
      <h2 className='self-center text-lg font-semibold'>
        <span className='sr-only'>Step {number}: </span>
        {title}
      </h2>
      <div className='col-start-2 min-w-0 space-y-4'>{children}</div>
    </li>
  )
}

type SecretProps = {
  provider: Provider
  created: CreatedConnection
  onStartOver: () => void
}

function ConnectionSecret({ provider, created, onStartOver }: SecretProps) {
  const isConnector = provider.connect === 'connector'
  const prompt = isConnector ? created.connector_prompt : created.paste_prompt
  const launchUrl = buildLaunchUrl(provider.launch_url, prompt)
  const openLink = launchUrl && (
    <LaunchLink href={launchUrl} label={`Open ${provider.name}`} />
  )
  return (
    <div className='space-y-4'>
      <Alert className='border-brand-gold/60 bg-brand-gold/10'>
        <ShieldAlert aria-hidden='true' />
        <AlertTitle className='line-clamp-none'>
          Keep this to yourself
        </AlertTitle>
        <AlertDescription>
          This {isConnector ? 'link' : 'prompt'} contains a secret. It is shown
          only once, and anyone who has it can act as you in the chapter. If it
          leaks, revoke the connection and create a new one.
        </AlertDescription>
      </Alert>

      {isConnector && (
        <div className='grid gap-1.5'>
          <Label htmlFor='connector-url'>Your connector link</Label>
          <div className='flex gap-2'>
            <Input
              id='connector-url'
              data-testid='connector-url'
              readOnly
              value={created.mcp_url}
              className='font-mono text-xs'
              onFocus={(event) => event.target.select()}
            />
            <CopyButton text={created.mcp_url} size='default' />
          </div>
        </div>
      )}

      <ol className='list-decimal space-y-1 ps-5 text-sm'>
        {provider.steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>

      <div className='grid gap-1.5'>
        <p className='text-sm font-medium'>Set-up prompt</p>
        <pre
          data-testid={isConnector ? 'connector-prompt' : 'paste-prompt'}
          tabIndex={0}
          className='max-h-56 overflow-auto rounded-lg border bg-muted/50 p-3 font-sans text-sm break-words whitespace-pre-wrap outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50'
        >
          {prompt}
        </pre>
        <div className='flex flex-wrap gap-2'>
          <CopyButton text={prompt} label='Copy prompt' />
          {openLink}
        </div>
      </div>

      <Button type='button' variant='ghost' size='sm' onClick={onStartOver}>
        Choose a different agent
      </Button>
    </div>
  )
}

function PendingConnections({
  connections,
}: {
  connections: AgentConnection[]
}) {
  const revoke = useRevokeConnection()
  if (connections.length === 0) return null
  return (
    <div className='rounded-lg border p-4'>
      <p className='text-sm font-medium'>Connections not used yet</p>
      <p className='mt-1 text-sm text-muted-foreground'>
        Their secret was shown once and cannot be shown again. If you no longer
        have it, revoke the connection and create a new one.
      </p>
      <ul className='mt-3 divide-y'>
        {connections.map((connection) => (
          <li
            key={connection.id}
            data-testid='pending-connection'
            className='flex flex-wrap items-center justify-between gap-2 py-2 text-sm'
          >
            <span>
              <span className='font-medium'>{connection.label}</span>{' '}
              <span className='text-muted-foreground'>
                created {relativeTime(connection.created_at)}, token{' '}
                <span className='font-mono'>{connection.token_hint}…</span>
              </span>
            </span>
            <Button
              type='button'
              variant='outline'
              size='sm'
              disabled={revoke.isPending}
              onClick={() => revoke.mutate(connection.id)}
            >
              Revoke
            </Button>
          </li>
        ))}
      </ul>
    </div>
  )
}

type WaitingRowProps = {
  waiting: boolean
  connected: boolean
}

function WaitingRow({ waiting, connected }: WaitingRowProps) {
  if (connected) {
    return (
      <p
        role='status'
        className='flex items-center gap-2 text-sm font-medium text-success'
      >
        <CircleCheck className='size-4' aria-hidden='true' />
        Connected. This agent can now act for you in the chapter.
      </p>
    )
  }
  if (!waiting) {
    return (
      <p className='text-sm text-muted-foreground'>
        Once your agent makes its first call, this page unlocks by itself.
      </p>
    )
  }
  return (
    <div
      data-testid='waiting-for-agent'
      role='status'
      aria-live='polite'
      className='flex items-center gap-3 rounded-lg border bg-muted/40 px-4 py-3 text-sm'
    >
      <span
        aria-hidden='true'
        className={cn('agent-pulse size-2.5 rounded-full bg-brand-gold')}
      />
      <span>
        Waiting for your agent's first call…{' '}
        <span className='text-muted-foreground'>
          This page updates by itself.
        </span>
      </span>
    </div>
  )
}
