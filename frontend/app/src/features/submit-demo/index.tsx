import { useState } from 'react'
import { Bot, CheckCircle, Presentation } from 'lucide-react'
import { toast } from 'sonner'
import { type SubmitDemoInput } from '@/lib/types'
import { useSession } from '@/context/session-context'
import { useActionMutation } from '@/hooks/use-action'
import { useAgentHub } from '@/hooks/use-agent-hub'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { Field } from '@/components/field'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { PromptLaunchButtons } from '@/features/agent-hub/launch-buttons'

const TARGET_EVENTS = [
  { id: 'jan_7th', label: 'Jan 7th' },
  { id: 'later_event', label: 'Later event' },
] as const

type FormValues = {
  name: string
  email: string
  organisation: string
  demo_title: string
  description: string
  target_event: string
  demo_url: string
  notes: string
}

function getInitialValues(name: string, email: string): FormValues {
  return {
    name,
    email,
    organisation: '',
    demo_title: '',
    description: '',
    target_event: '',
    demo_url: '',
    notes: '',
  }
}

export function SubmitDemoPage() {
  const { member } = useSession()
  const { data: hub } = useAgentHub()
  const demoPrompt = hub?.prompts.find((prompt) => prompt.id === 'submit_demo')
  const [submitted, setSubmitted] = useState(false)
  const [values, setValues] = useState(() =>
    getInitialValues(member.name, member.email)
  )

  const set = (change: Partial<FormValues>) =>
    setValues((current) => ({ ...current, ...change }))

  const submit = useActionMutation('submit_demo', {
    onSuccess: () => {
      toast.success('Demo submitted!')
      setSubmitted(true)
    },
  })

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault()
    const input: SubmitDemoInput = {
      name: values.name.trim(),
      email: values.email.trim(),
      organisation: values.organisation.trim() || undefined,
      demo_title: values.demo_title.trim(),
      description: values.description.trim(),
      target_event: values.target_event,
      demo_url: values.demo_url.trim() || undefined,
      notes: values.notes.trim() || undefined,
    }
    submit.mutate(input)
  }

  const handleReset = () => {
    setValues(getInitialValues(member.name, member.email))
    setSubmitted(false)
  }

  if (submitted) {
    return (
      <Main className='max-w-3xl'>
        <PageHeader eyebrow='Community' title='Submit a Demo' />
        <Card>
          <CardContent className='py-12 text-center'>
            <CheckCircle
              className='mx-auto mb-4 size-12 text-green-600'
              aria-hidden='true'
            />
            <h2 className='mb-2 text-xl font-semibold'>
              Thank you for your submission!
            </h2>
            <p className='mb-6 text-muted-foreground'>
              We've received your demo submission. A chapter organiser will
              review it and get back to you.
            </p>
            <Button onClick={handleReset}>Submit another demo</Button>
          </CardContent>
        </Card>
      </Main>
    )
  }

  return (
    <Main className='max-w-3xl'>
      <PageHeader
        eyebrow='Community'
        title='Submit a Demo'
        description="Share what you're building for the open agentic web. Submit your demo to present at a chapter event."
      />
      <Alert className='mb-6'>
        <Bot aria-hidden='true' />
        <AlertTitle className='line-clamp-none'>
          Your agent can help you submit
        </AlertTitle>
        <AlertDescription className='gap-3'>
          <p>
            Ask your agent about your project and it will fill in the form for
            you, then submit once you confirm.
          </p>
          {hub && demoPrompt && (
            <PromptLaunchButtons
              prompt={demoPrompt.prompt}
              providers={hub.providers}
            />
          )}
        </AlertDescription>
      </Alert>

      <Card>
        <CardContent>
          <form className='grid gap-5' onSubmit={handleSubmit}>
            <div className='grid gap-5 sm:grid-cols-2'>
              <Field id='demo-name' label='Full Name'>
                <Input
                  id='demo-name'
                  required
                  maxLength={120}
                  value={values.name}
                  onChange={(e) => set({ name: e.target.value })}
                />
              </Field>
              <Field id='demo-email' label='Email Address'>
                <Input
                  id='demo-email'
                  type='email'
                  required
                  maxLength={320}
                  value={values.email}
                  onChange={(e) => set({ email: e.target.value })}
                />
              </Field>
            </div>

            <Field
              id='demo-organisation'
              label='Organisation / Project / Affiliation'
              hint='Optional'
            >
              <Input
                id='demo-organisation'
                maxLength={200}
                value={values.organisation}
                onChange={(e) => set({ organisation: e.target.value })}
              />
            </Field>

            <Field id='demo-title' label='Demo Title'>
              <Input
                id='demo-title'
                required
                maxLength={200}
                placeholder='e.g. "Building AI agents with NANDA protocol"'
                value={values.demo_title}
                onChange={(e) => set({ demo_title: e.target.value })}
              />
            </Field>

            <Field
              id='demo-description'
              label='What are you building for the open agentic web?'
              hint='Describe your project and what you would like to demo.'
            >
              <Textarea
                id='demo-description'
                required
                rows={5}
                placeholder='Tell us about your project, what problem it solves, and what you plan to demonstrate...'
                value={values.description}
                onChange={(e) => set({ description: e.target.value })}
              />
            </Field>

            <Field
              id='demo-target-event'
              label='Which event would you like to present at?'
            >
              <Select
                value={values.target_event}
                onValueChange={(value) => set({ target_event: value })}
                required
              >
                <SelectTrigger id='demo-target-event'>
                  <SelectValue placeholder='Select an event' />
                </SelectTrigger>
                <SelectContent>
                  {TARGET_EVENTS.map((event) => (
                    <SelectItem key={event.id} value={event.id}>
                      {event.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>

            <Field
              id='demo-url'
              label='Link to Demo, Repo, or Website'
              hint='Optional'
            >
              <Input
                id='demo-url'
                type='url'
                maxLength={500}
                placeholder='https://'
                value={values.demo_url}
                onChange={(e) => set({ demo_url: e.target.value })}
              />
            </Field>

            <Field
              id='demo-notes'
              label='Anything else we should know?'
              hint='Preferred dates, A/V needs, co-presenters, etc. (Optional)'
            >
              <Textarea
                id='demo-notes'
                rows={3}
                value={values.notes}
                onChange={(e) => set({ notes: e.target.value })}
              />
            </Field>

            <div className='flex justify-end gap-2'>
              <Button type='button' variant='outline' onClick={handleReset}>
                Reset
              </Button>
              <Button type='submit' disabled={submit.isPending}>
                <Presentation aria-hidden='true' className='mr-2 size-4' />
                Submit Demo
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </Main>
  )
}
