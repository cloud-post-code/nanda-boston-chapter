import { useId, useState } from 'react'
import { Link } from '@tanstack/react-router'
import { Check, MessageSquare, UserPlus } from 'lucide-react'
import { toast } from 'sonner'
import {
  type ActionName,
  type ConnectionStatus,
  type PublicMember,
} from '@/lib/types'
import { useActionMutation, useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'

const TOUCHED: ActionName[] = [
  'list_members',
  'find_matches',
  'list_connections',
  'check_inbox',
  'dashboard_summary',
]

type Props = {
  member: PublicMember
  status: ConnectionStatus
}

/** The one button on a member card, chosen by how you two are connected. */
export function MemberAction({ member, status }: Props) {
  if (status === 'you') return null
  if (status === 'none') return <ConnectDialog member={member} />
  if (status === 'requested_you') return <RespondDialog member={member} />
  if (status === 'requested_by_you') {
    return (
      <Button variant='secondary' disabled className='w-full'>
        <Check aria-hidden='true' />
        Requested
      </Button>
    )
  }
  return (
    <Button asChild variant='outline' className='w-full'>
      <Link to='/messages' search={{ member: member.id }}>
        <MessageSquare aria-hidden='true' />
        Message
      </Link>
    </Button>
  )
}

function ConnectDialog({ member }: { member: PublicMember }) {
  const noteId = useId()
  const [open, setOpen] = useState(false)
  const [note, setNote] = useState('')
  const request = useActionMutation('request_introduction', {
    invalidates: TOUCHED,
    onSuccess: () => {
      toast.success(`Introduction request sent to ${member.name}.`)
      setOpen(false)
      setNote('')
    },
  })
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button className='w-full'>
          <UserPlus aria-hidden='true' />
          Connect
        </Button>
      </DialogTrigger>
      <DialogContent>
        <form
          className='grid gap-4'
          onSubmit={(event) => {
            event.preventDefault()
            request.mutate({ member_id: member.id, note: note.trim() })
          }}
        >
          <DialogHeader>
            <DialogTitle>Ask {member.name} for an introduction</DialogTitle>
            <DialogDescription>
              The request waits in their inbox until they accept or decline. You
              can message each other once they accept.
            </DialogDescription>
          </DialogHeader>
          <div className='grid gap-1.5'>
            <Label htmlFor={noteId}>Note (optional)</Label>
            <Textarea
              id={noteId}
              rows={4}
              maxLength={1000}
              placeholder='Why you would like to meet'
              value={note}
              onChange={(event) => setNote(event.target.value)}
            />
          </div>
          <DialogFooter>
            <Button type='submit' disabled={request.isPending}>
              Send request
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

function RespondDialog({ member }: { member: PublicMember }) {
  const [open, setOpen] = useState(false)
  // The directory does not carry the request itself, so look it up on open.
  const { data } = useActionQuery('list_connections', {}, { enabled: open })
  const request = data?.incoming.find((item) => item.member.id === member.id)
  const respond = useActionMutation('respond_to_introduction', {
    invalidates: TOUCHED,
    onSuccess: (result) => {
      toast.success(
        result.status === 'accepted'
          ? `You and ${member.name} are now connected.`
          : `Declined ${member.name}'s request.`
      )
      setOpen(false)
    },
  })
  const answer = (accept: boolean) => {
    if (request) {
      respond.mutate({ connection_id: request.connection_id, accept })
    }
  }
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button className='w-full'>Respond</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{member.name} asks for an introduction</DialogTitle>
          <DialogDescription>
            Accepting lets you message each other.
          </DialogDescription>
        </DialogHeader>
        {!data ? (
          <Skeleton className='h-12' />
        ) : !request ? (
          <p className='text-sm text-muted-foreground'>
            This request is no longer waiting. Close this and refresh the page.
          </p>
        ) : request.note ? (
          <blockquote className='border-s-2 ps-3 text-sm'>
            {request.note}
          </blockquote>
        ) : (
          <p className='text-sm text-muted-foreground'>They left no note.</p>
        )}
        <DialogFooter>
          <Button
            variant='outline'
            disabled={!request || respond.isPending}
            onClick={() => answer(false)}
          >
            Decline
          </Button>
          <Button
            disabled={!request || respond.isPending}
            onClick={() => answer(true)}
          >
            Accept
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
