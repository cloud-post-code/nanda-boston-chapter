import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Bot } from 'lucide-react'
import { toast } from 'sonner'
import { type Member, type ProfileInput, type Session } from '@/lib/types'
import { useSession } from '@/context/session-context'
import { actionKey, useActionMutation } from '@/hooks/use-action'
import { useAgentHub } from '@/hooks/use-agent-hub'
import { meQueryOptions } from '@/hooks/use-session'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Field } from '@/components/field'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { TagInput } from '@/components/tag-input'
import { PromptLaunchButtons } from '@/features/agent-hub/launch-buttons'

type Values = Required<ProfileInput>

function toValues(member: Member): Values {
  return {
    name: member.name,
    headline: member.headline,
    organisation: member.organisation,
    location: member.location,
    bio: member.bio,
    interests: member.interests,
    offers: member.offers,
    needs: member.needs,
    linkedin_url: member.linkedin_url,
    website_url: member.website_url,
  }
}

export function ProfilePage() {
  const { member } = useSession()
  const { data: hub } = useAgentHub()
  const profilePrompt = hub?.prompts.find((prompt) => prompt.id === 'profile')

  return (
    <Main className='max-w-3xl'>
      <PageHeader
        eyebrow='Your membership'
        title='Profile'
        description={`Signed in as ${member.email}. Other members see everything below except your email.`}
      />
      <Alert className='mb-6'>
        <Bot aria-hidden='true' />
        <AlertTitle className='line-clamp-none'>
          Your agent can keep this current
        </AlertTitle>
        <AlertDescription className='gap-3'>
          <p>
            Ask it to compare your profile with what it knows about your work.
            It proposes changes and applies the ones you approve.
          </p>
          {hub && profilePrompt && (
            <PromptLaunchButtons
              prompt={profilePrompt.prompt}
              providers={hub.providers}
            />
          )}
        </AlertDescription>
      </Alert>
      <ProfileForm key={member.id} member={member} />
    </Main>
  )
}

function ProfileForm({ member }: { member: Member }) {
  const queryClient = useQueryClient()
  const [values, setValues] = useState(() => toValues(member))
  const set = (change: Partial<Values>) =>
    setValues((current) => ({ ...current, ...change }))
  const save = useActionMutation('update_profile', {
    invalidates: ['list_members', 'find_matches'],
    onSuccess: (result) => {
      queryClient.setQueryData<Session>(meQueryOptions.queryKey, (session) =>
        session ? { ...session, member: result.member } : session
      )
      void queryClient.invalidateQueries({ queryKey: actionKey('whoami') })
      toast.success('Profile saved.')
    },
  })
  const text = (key: 'name' | 'headline' | 'organisation' | 'location') => ({
    id: `profile-${key}`,
    value: values[key],
    onChange: (event: React.ChangeEvent<HTMLInputElement>) =>
      set({ [key]: event.target.value }),
  })

  return (
    <Card>
      <CardContent>
        <form
          className='grid gap-5'
          onSubmit={(event) => {
            event.preventDefault()
            save.mutate({ ...values, name: values.name.trim() })
          }}
        >
          <div className='grid gap-5 sm:grid-cols-2'>
            <Field id='profile-name' label='Name'>
              <Input required maxLength={120} {...text('name')} />
            </Field>
            <Field id='profile-headline' label='Headline'>
              <Input maxLength={200} {...text('headline')} />
            </Field>
            <Field id='profile-organisation' label='Organisation'>
              <Input {...text('organisation')} />
            </Field>
            <Field id='profile-location' label='Location'>
              <Input {...text('location')} />
            </Field>
          </div>
          <Field id='profile-bio' label='Bio'>
            <Textarea
              id='profile-bio'
              rows={4}
              value={values.bio}
              onChange={(event) => set({ bio: event.target.value })}
            />
          </Field>
          <ListFields values={values} set={set} />
          <div className='grid gap-5 sm:grid-cols-2'>
            <Field id='profile-linkedin' label='LinkedIn URL'>
              <Input
                id='profile-linkedin'
                type='url'
                placeholder='https://'
                value={values.linkedin_url}
                onChange={(event) => set({ linkedin_url: event.target.value })}
              />
            </Field>
            <Field id='profile-website' label='Website URL'>
              <Input
                id='profile-website'
                type='url'
                placeholder='https://'
                value={values.website_url}
                onChange={(event) => set({ website_url: event.target.value })}
              />
            </Field>
          </div>
          <div className='flex justify-end gap-2'>
            <Button
              type='button'
              variant='outline'
              onClick={() => setValues(toValues(member))}
            >
              Reset
            </Button>
            <Button type='submit' disabled={save.isPending}>
              Save profile
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  )
}

const LIST_FIELDS = [
  {
    key: 'offers',
    label: 'What you offer',
    hint: 'Help you can give other members. Press Enter after each one.',
  },
  {
    key: 'needs',
    label: 'What you need',
    hint: 'What you are looking for. Members are matched on this.',
  },
  {
    key: 'interests',
    label: 'Interests',
    hint: 'Topics you follow.',
  },
] as const

type ListFieldsProps = {
  values: Values
  set: (change: Partial<Values>) => void
}

function ListFields({ values, set }: ListFieldsProps) {
  return (
    <>
      {LIST_FIELDS.map((field) => (
        <Field
          key={field.key}
          id={`profile-${field.key}`}
          label={field.label}
          hint={field.hint}
        >
          <TagInput
            id={`profile-${field.key}`}
            aria-describedby={`profile-${field.key}-hint`}
            value={values[field.key]}
            onChange={(next) => set({ [field.key]: next })}
          />
        </Field>
      ))}
    </>
  )
}
