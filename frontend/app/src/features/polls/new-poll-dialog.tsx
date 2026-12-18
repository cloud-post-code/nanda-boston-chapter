import { useState } from 'react'
import { Plus, X } from 'lucide-react'
import { toast } from 'sonner'
import { toIsoWithOffset } from '@/lib/format'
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
import { Field } from '@/components/field'

const MIN_OPTIONS = 2
const MAX_OPTIONS = 8

export function NewPollDialog({ onClose }: { onClose: () => void }) {
  const [question, setQuestion] = useState('')
  const [options, setOptions] = useState(['', ''])
  const [closesAt, setClosesAt] = useState('')
  const [error, setError] = useState('')
  const create = useActionMutation('create_poll', {
    invalidates: ['list_polls'],
    onSuccess: () => {
      toast.success('Poll created.')
      onClose()
    },
  })
  function submit(event: React.FormEvent) {
    event.preventDefault()
    const filled = options.map((option) => option.trim()).filter(Boolean)
    if (filled.length < MIN_OPTIONS) {
      return setError('Give at least two options.')
    }
    const closes = closesAt ? new Date(closesAt) : null
    if (closes && closes <= new Date()) {
      return setError('The closing time must be in the future.')
    }
    setError('')
    create.mutate({
      question: question.trim(),
      options: filled,
      ...(closes && { closes_at: toIsoWithOffset(closes) }),
    })
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className='max-h-[90svh] overflow-y-auto'>
        <form className='grid gap-4' onSubmit={submit}>
          <DialogHeader>
            <DialogTitle>New poll</DialogTitle>
            <DialogDescription>
              Ask the chapter a question with two to eight options.
            </DialogDescription>
          </DialogHeader>
          <Field id='poll-question' label='Question'>
            <Input
              id='poll-question'
              required
              maxLength={300}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
            />
          </Field>
          <OptionFields options={options} setOptions={setOptions} />
          <Field
            id='poll-closes'
            label='Closes (optional)'
            hint='Leave empty to keep the poll open. Times are in your timezone.'
          >
            <Input
              id='poll-closes'
              type='datetime-local'
              aria-describedby='poll-closes-hint'
              value={closesAt}
              onChange={(event) => setClosesAt(event.target.value)}
            />
          </Field>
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
              Create poll
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

type OptionFieldsProps = {
  options: string[]
  setOptions: React.Dispatch<React.SetStateAction<string[]>>
}

function OptionFields({ options, setOptions }: OptionFieldsProps) {
  const setOption = (index: number, text: string) =>
    setOptions((current) => current.map((o, i) => (i === index ? text : o)))
  return (
    <fieldset className='grid gap-2'>
      <legend className='mb-1.5 text-sm font-medium'>Options</legend>
      {options.map((option, index) => (
        <div key={index} className='flex gap-2'>
          <Input
            aria-label={`Option ${index + 1}`}
            placeholder={`Option ${index + 1}`}
            maxLength={200}
            value={option}
            onChange={(event) => setOption(index, event.target.value)}
          />
          <Button
            type='button'
            variant='ghost'
            size='icon'
            disabled={options.length <= MIN_OPTIONS}
            onClick={() =>
              setOptions((current) => current.filter((_, i) => i !== index))
            }
          >
            <X aria-hidden='true' />
            <span className='sr-only'>Remove option {index + 1}</span>
          </Button>
        </div>
      ))}
      <Button
        type='button'
        variant='outline'
        size='sm'
        className='justify-self-start'
        disabled={options.length >= MAX_OPTIONS}
        onClick={() => setOptions((current) => [...current, ''])}
      >
        <Plus aria-hidden='true' />
        Add option
      </Button>
    </fieldset>
  )
}
