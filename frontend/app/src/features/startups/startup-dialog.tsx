import { useState } from 'react'
import { toast } from 'sonner'
import {
  FUNDING_LABELS,
  FUNDING_STATUSES,
  STAGE_LABELS,
  STARTUP_STAGES,
  type Startup,
  type StartupInput,
} from '@/lib/types'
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
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'
import { Field } from '@/components/field'
import { TagInput } from '@/components/tag-input'

const UNSET = 'unset'

type Props = {
  /** The startup to edit, or null to register a new one. */
  startup: Startup | null
  onClose: () => void
}

function initialValues(startup: Startup | null): Required<StartupInput> {
  return {
    name: startup?.name ?? '',
    tagline: startup?.tagline ?? '',
    description: startup?.description ?? '',
    stage: startup?.stage ?? '',
    technologies: startup?.technologies ?? [],
    funding_status: startup?.funding_status ?? '',
    seeking_investment: startup?.seeking_investment ?? false,
    website_url: startup?.website_url ?? '',
  }
}

export function StartupDialog({ startup, onClose }: Props) {
  const [values, setValues] = useState(() => initialValues(startup))
  const set = (change: Partial<StartupInput>) =>
    setValues((current) => ({ ...current, ...change }))
  const done = (message: string) => () => {
    toast.success(message)
    onClose()
  }
  const register = useActionMutation('register_startup', {
    invalidates: ['list_startups', 'get_chapter_info'],
    onSuccess: done('Startup registered.'),
  })
  const update = useActionMutation('update_startup', {
    invalidates: ['list_startups'],
    onSuccess: done('Startup updated.'),
  })
  const isPending = register.isPending || update.isPending

  function submit(event: React.FormEvent) {
    event.preventDefault()
    const input = { ...values, name: values.name.trim() }
    if (startup) update.mutate({ startup_id: startup.id, ...input })
    else register.mutate(input)
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className='max-h-[90svh] overflow-y-auto sm:max-w-xl'>
        <form className='grid gap-4' onSubmit={submit}>
          <DialogHeader>
            <DialogTitle>
              {startup ? `Edit ${startup.name}` : 'Register a startup'}
            </DialogTitle>
            <DialogDescription>
              Shown to every member in the chapter's startup directory.
            </DialogDescription>
          </DialogHeader>
          <StartupFields values={values} set={set} />
          <DialogFooter>
            <Button type='button' variant='outline' onClick={onClose}>
              Cancel
            </Button>
            <Button type='submit' disabled={isPending}>
              {startup ? 'Save changes' : 'Register startup'}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

type FieldsProps = {
  values: Required<StartupInput>
  set: (change: Partial<StartupInput>) => void
}

function StartupFields({ values, set }: FieldsProps) {
  return (
    <>
      <Field id='startup-name' label='Name'>
        <Input
          id='startup-name'
          required
          maxLength={120}
          value={values.name}
          onChange={(event) => set({ name: event.target.value })}
        />
      </Field>
      <Field id='startup-tagline' label='Tagline'>
        <Input
          id='startup-tagline'
          maxLength={200}
          value={values.tagline}
          onChange={(event) => set({ tagline: event.target.value })}
        />
      </Field>
      <Field id='startup-description' label='Description'>
        <Textarea
          id='startup-description'
          rows={3}
          value={values.description}
          onChange={(event) => set({ description: event.target.value })}
        />
      </Field>
      <div className='grid gap-4 sm:grid-cols-2'>
        <EnumSelect
          id='startup-stage'
          label='Stage'
          value={values.stage}
          options={STARTUP_STAGES}
          labels={STAGE_LABELS}
          onChange={(stage) => set({ stage })}
        />
        <EnumSelect
          id='startup-funding'
          label='Funding status'
          value={values.funding_status}
          options={FUNDING_STATUSES}
          labels={FUNDING_LABELS}
          onChange={(status) => set({ funding_status: status })}
        />
      </div>
      <Field
        id='startup-technologies'
        label='Technologies'
        hint='Press Enter after each one.'
      >
        <TagInput
          id='startup-technologies'
          aria-describedby='startup-technologies-hint'
          value={values.technologies}
          onChange={(technologies) => set({ technologies })}
        />
      </Field>
      <Field id='startup-website' label='Website'>
        <Input
          id='startup-website'
          type='url'
          placeholder='https://'
          value={values.website_url}
          onChange={(event) => set({ website_url: event.target.value })}
        />
      </Field>
      <div className='flex items-center gap-2'>
        <Switch
          id='startup-seeking'
          checked={values.seeking_investment}
          onCheckedChange={(checked) => set({ seeking_investment: checked })}
        />
        <Label htmlFor='startup-seeking'>Seeking investment</Label>
      </div>
    </>
  )
}

type EnumSelectProps<T extends string> = {
  id: string
  label: string
  value: T | ''
  options: readonly T[]
  labels: Record<T, string>
  onChange: (value: T | '') => void
}

/** A select over a fixed list, with "Not set" for the empty value. */
function EnumSelect<T extends string>(props: EnumSelectProps<T>) {
  const { id, label, value, options, labels, onChange } = props
  return (
    <div className='grid gap-1.5'>
      <Label htmlFor={id}>{label}</Label>
      <Select
        value={value || UNSET}
        onValueChange={(next) =>
          onChange(options.find((option) => option === next) ?? '')
        }
      >
        <SelectTrigger id={id} className='w-full'>
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={UNSET}>Not set</SelectItem>
          {options.map((option) => (
            <SelectItem key={option} value={option}>
              {labels[option]}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}
