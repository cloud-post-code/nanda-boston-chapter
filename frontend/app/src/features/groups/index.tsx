import { useState } from 'react'
import { Plus, UsersRound } from 'lucide-react'
import { toast } from 'sonner'
import { count } from '@/lib/format'
import { type Group } from '@/lib/types'
import { useActionMutation, useActionQuery } from '@/hooks/use-action'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { EmptyState } from '@/components/empty-state'
import { Field } from '@/components/field'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'

export function GroupsPage() {
  const [creating, setCreating] = useState(false)
  const { data } = useActionQuery('list_groups', {})

  return (
    <Main>
      <PageHeader
        title='Groups'
        description='Find your people and share ideas around what matters to you.'
      >
        <Button onClick={() => setCreating(true)}>
          <Plus aria-hidden='true' />
          Create Group
        </Button>
      </PageHeader>

      {!data ? (
        <CardGridSkeleton />
      ) : data.groups.length === 0 ? (
        <EmptyState
          icon={UsersRound}
          title='No groups yet'
          description='Be the first to create a group!'
        />
      ) : (
        <ul className='grid gap-4 md:grid-cols-2 xl:grid-cols-3'>
          {data.groups.map((group) => (
            <li key={group.id}>
              <GroupCard group={group} />
            </li>
          ))}
        </ul>
      )}

      {creating && <CreateGroupDialog onClose={() => setCreating(false)} />}
    </Main>
  )
}

function GroupCard({ group }: { group: Group }) {
  const join = useActionMutation('join_group', { invalidates: ['list_groups'] })
  const leave = useActionMutation('leave_group', {
    invalidates: ['list_groups'],
  })
  const isPending = join.isPending || leave.isPending
  return (
    <Card data-testid='group-card' className='h-full py-5'>
      <CardContent className='flex h-full flex-col gap-3 px-5'>
        <div className='flex items-start justify-between gap-2'>
          <h2 className='font-semibold break-words'>{group.name}</h2>
          {group.joined && <Badge variant='secondary'>Joined</Badge>}
        </div>
        <p className='grow text-sm text-muted-foreground'>
          {group.description || 'No description yet.'}
        </p>
        <div className='flex items-center justify-between gap-2'>
          <span className='text-sm text-muted-foreground'>
            {count(group.members, 'member')}
          </span>
          {group.joined ? (
            <Button
              variant='outline'
              size='sm'
              disabled={isPending}
              onClick={() => leave.mutate({ group_id: group.id })}
            >
              Leave
            </Button>
          ) : (
            <Button
              size='sm'
              disabled={isPending}
              onClick={() => join.mutate({ group_id: group.id })}
            >
              Join
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

function CreateGroupDialog({ onClose }: { onClose: () => void }) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const create = useActionMutation('create_group', {
    invalidates: ['list_groups'],
    onSuccess: () => {
      toast.success('Group created. You are its first member.')
      onClose()
    },
  })
  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent>
        <form
          className='grid gap-4'
          onSubmit={(event) => {
            event.preventDefault()
            create.mutate({
              name: name.trim(),
              description: description.trim(),
            })
          }}
        >
          <DialogHeader>
            <DialogTitle>Create a group</DialogTitle>
            <DialogDescription>
              A group gathers members around one interest. You join it
              automatically.
            </DialogDescription>
          </DialogHeader>
          <Field id='group-name' label='Name'>
            <Input
              id='group-name'
              required
              maxLength={120}
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </Field>
          <Field id='group-description' label='Description'>
            <Textarea
              id='group-description'
              rows={3}
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
          </Field>
          <DialogFooter>
            <Button type='button' variant='outline' onClick={onClose}>
              Cancel
            </Button>
            <Button type='submit' disabled={create.isPending}>
              Create group
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
