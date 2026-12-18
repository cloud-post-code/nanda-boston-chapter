import { useState } from 'react'
import { toast } from 'sonner'
import { localDateTime, toIsoWithOffset } from '@/lib/format'
import { useActionMutation } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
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
import { Field } from '@/components/field'

const EMPTY = {
  title: '',
  date: '',
  startTime: '',
  endTime: '',
  location: '',
  url: '',
  description: '',
}

type FieldKey = keyof typeof EMPTY
type Bind = (key: FieldKey) => {
  value: string
  onChange: (
    event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => void
}

export function CreateEventDialog({ onClose }: { onClose: () => void }) {
  const [values, setValues] = useState(EMPTY)
  const [error, setError] = useState('')
  const create = useActionMutation('create_event', {
    invalidates: ['list_events', 'dashboard_summary', 'get_chapter_info'],
    onSuccess: () => {
      toast.success('Event created.')
      onClose()
    },
  })
  const bind: Bind = (key) => ({
    value: values[key],
    onChange: (
      event: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
    ) => setValues((current) => ({ ...current, [key]: event.target.value })),
  })

  function submit(event: React.FormEvent) {
    event.preventDefault()
    const start = localDateTime(values.date, values.startTime)
    const end = localDateTime(values.date, values.endTime)
    if (!start) return setError('Choose a start date and time.')
    if (end && end <= start) return setError('The end must be after the start.')
    setError('')
    // Times are sent with the browser's UTC offset, so the server stores the
    // moment the member meant.
    create.mutate({
      title: values.title.trim(),
      starts_at: toIsoWithOffset(start),
      ...(end && { ends_at: toIsoWithOffset(end) }),
      location: values.location.trim(),
      url: values.url.trim(),
      description: values.description.trim(),
    })
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className='max-h-[90svh] overflow-y-auto sm:max-w-xl'>
        <form className='grid gap-4' onSubmit={submit}>
          <DialogHeader>
            <DialogTitle>Create an event</DialogTitle>
            <DialogDescription>
              Every member sees it and can RSVP. Times are in your timezone.
            </DialogDescription>
          </DialogHeader>
          <EventFields bind={bind} />
          {error && (
            <p role='alert' className='text-sm text-destructive'>
              {error}
            </p>
          )}
          <DialogFooter>
            <Button type='button' variant='outline' onClick={onClose}>
              Cancel
            </Button>
            <Button type='submit' disabled={create.isPending}>
              Create event
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

function EventFields({ bind }: { bind: Bind }) {
  return (
    <>
      <Field id='event-title' label='Title'>
        <Input id='event-title' required maxLength={200} {...bind('title')} />
      </Field>
      <div className='grid gap-4 sm:grid-cols-3'>
        <Field id='event-date' label='Date'>
          <Input id='event-date' type='date' required {...bind('date')} />
        </Field>
        <Field id='event-start' label='Start time'>
          <Input id='event-start' type='time' required {...bind('startTime')} />
        </Field>
        <Field id='event-end' label='End time (optional)'>
          <Input id='event-end' type='time' {...bind('endTime')} />
        </Field>
      </div>
      <Field id='event-location' label='Location'>
        <Input id='event-location' {...bind('location')} />
      </Field>
      <Field id='event-url' label='Link'>
        <Input
          id='event-url'
          type='url'
          placeholder='https://'
          {...bind('url')}
        />
      </Field>
      <Field id='event-description' label='Description'>
        <Textarea id='event-description' rows={3} {...bind('description')} />
      </Field>
    </>
  )
}
