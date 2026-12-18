import { useState } from 'react'
import { Send, Users } from 'lucide-react'
import { relativeTime } from '@/lib/format'
import { type Invite } from '@/lib/types'
import { cn } from '@/lib/utils'
import { useActionMutation, useActionQuery } from '@/hooks/use-action'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Textarea } from '@/components/ui/textarea'
import { CopyButton } from '@/components/copy-button'
import { EmptyState } from '@/components/empty-state'
import { Field } from '@/components/field'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'

const NO_EMAIL_NOTE =
  'The chapter does not send email. Copy this personal join link and share it yourself.'

export function InvitesPage() {
  const { data } = useActionQuery('list_invites', {})
  return (
    <Main>
      <PageHeader
        eyebrow='Community'
        title='Invites & referrals'
        description='Invite someone new to join the chapter.'
      />
      <Tabs defaultValue='send'>
        <TabsList>
          <TabsTrigger value='send'>Send Invite</TabsTrigger>
          <TabsTrigger value='mine'>My Invitations</TabsTrigger>
        </TabsList>
        <TabsContent value='send' className='space-y-6'>
          <InviteForm />
          <ReferralStats
            sent={data?.sent}
            accepted={data?.accepted}
            pending={data?.pending}
          />
        </TabsContent>
        <TabsContent value='mine'>
          <InviteList invites={data?.invites} />
        </TabsContent>
      </Tabs>
    </Main>
  )
}

function InviteForm() {
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [message, setMessage] = useState('')
  const [sent, setSent] = useState<Invite | null>(null)
  const send = useActionMutation('send_invite', {
    invalidates: ['list_invites'],
    onSuccess: (invite) => {
      setSent(invite)
      setEmail('')
      setName('')
      setMessage('')
    },
  })
  return (
    <Card>
      <CardHeader>
        <CardTitle className='text-xl'>
          <h2>Invite someone</h2>
        </CardTitle>
        <CardDescription>
          Create a personal join link for someone you want in the chapter.
        </CardDescription>
      </CardHeader>
      <CardContent className='space-y-4'>
        <form
          className='grid gap-4'
          onSubmit={(event) => {
            event.preventDefault()
            send.mutate({
              email: email.trim(),
              name: name.trim(),
              message: message.trim(),
            })
          }}
        >
          <div className='grid gap-4 sm:grid-cols-2'>
            <Field id='invite-email' label='Email address *'>
              <Input
                id='invite-email'
                type='email'
                required
                autoComplete='off'
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </Field>
            <Field id='invite-name' label='Name (optional)'>
              <Input
                id='invite-name'
                autoComplete='off'
                value={name}
                onChange={(event) => setName(event.target.value)}
              />
            </Field>
          </div>
          <Field id='invite-message' label='Personal message (optional)'>
            <Textarea
              id='invite-message'
              rows={3}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
            />
          </Field>
          <Button
            type='submit'
            className='justify-self-start'
            disabled={send.isPending}
          >
            <Send aria-hidden='true' />
            Send invitation
          </Button>
        </form>
        {sent && (
          <Alert
            data-testid='invite-result'
            className='border-brand-gold/60 bg-brand-gold/10'
          >
            <AlertTitle className='line-clamp-none'>
              Invitation created for {sent.email}
            </AlertTitle>
            <AlertDescription className='gap-3'>
              <p>{NO_EMAIL_NOTE}</p>
              <JoinLink url={sent.join_url} />
            </AlertDescription>
          </Alert>
        )}
      </CardContent>
    </Card>
  )
}

function JoinLink({ url }: { url: string }) {
  return (
    <div className='flex w-full gap-2'>
      <Input
        readOnly
        aria-label='Join link'
        data-testid='join-url'
        value={url}
        className='bg-background font-mono text-xs'
        onFocus={(event) => event.target.select()}
      />
      <CopyButton text={url} size='default' />
    </div>
  )
}

type StatsProps = {
  sent: number | undefined
  accepted: number | undefined
  pending: number | undefined
}

function ReferralStats({ sent, accepted, pending }: StatsProps) {
  const stats = [
    { label: 'Sent', value: sent, tone: '' },
    { label: 'Accepted', value: accepted, tone: 'text-success' },
    { label: 'Pending', value: pending, tone: 'text-brand-gold-ink' },
  ]
  return (
    <Card>
      <CardHeader>
        <CardTitle className='flex items-center gap-2 text-xl'>
          <Users className='size-5' aria-hidden='true' />
          <h2>Your referral stats</h2>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <dl className='grid grid-cols-3 gap-3'>
          {stats.map((stat) => (
            <div
              key={stat.label}
              className='flex flex-col-reverse items-center rounded-lg border py-4'
            >
              <dt className='text-sm text-muted-foreground'>{stat.label}</dt>
              <dd className={cn('text-3xl font-bold', stat.tone)}>
                {stat.value ?? <Skeleton className='my-1 h-7 w-8' />}
              </dd>
            </div>
          ))}
        </dl>
      </CardContent>
    </Card>
  )
}

function InviteList({ invites }: { invites: Invite[] | undefined }) {
  if (!invites) return <Skeleton className='h-32 rounded-xl' />
  if (invites.length === 0) {
    return (
      <Card>
        <EmptyState
          icon={Send}
          title='No invitations yet'
          description='Invitations you create are listed here with their join links.'
        />
      </Card>
    )
  }
  return (
    <div className='space-y-3'>
      <p className='text-sm text-muted-foreground'>{NO_EMAIL_NOTE}</p>
      <ul className='space-y-3'>
        {invites.map((invite) => (
          <li key={invite.id}>
            <Card data-testid='invite-row' className='py-4'>
              <CardContent className='space-y-3 px-4'>
                <div className='flex flex-wrap items-center justify-between gap-2'>
                  <p className='min-w-0 break-all'>
                    <span className='font-medium'>
                      {invite.name || invite.email}
                    </span>
                    {invite.name && (
                      <span className='text-muted-foreground'>
                        {' '}
                        · {invite.email}
                      </span>
                    )}
                  </p>
                  <span className='flex items-center gap-2 text-sm text-muted-foreground'>
                    {relativeTime(invite.sent_at)}
                    <Badge
                      variant={
                        invite.status === 'accepted' ? 'default' : 'secondary'
                      }
                    >
                      {invite.status === 'accepted' ? 'Accepted' : 'Pending'}
                    </Badge>
                  </span>
                </div>
                {invite.status !== 'accepted' && (
                  <JoinLink url={invite.join_url} />
                )}
              </CardContent>
            </Card>
          </li>
        ))}
      </ul>
    </div>
  )
}
