import { useState } from 'react'
import { ExternalLink, Presentation } from 'lucide-react'
import { ApiError } from '@/lib/api'
import { count, formatDateTime } from '@/lib/format'
import { type DemoSubmission } from '@/lib/types'
import { useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'

export function DemoSubmissionsPage() {
  const [filter, setFilter] = useState<string>('')
  const { data, error } = useActionQuery('list_demo_submissions', {
    target_event: filter || undefined,
  })
  const refused = error instanceof ApiError && error.code === 'admin_only'

  return (
    <Main>
      <PageHeader
        eyebrow='Organisers'
        title='Demo Submissions'
        description='People who want to present demos at chapter events.'
      >
        {data && data.target_events && (
          <Select value={filter} onValueChange={setFilter}>
            <SelectTrigger className='w-44'>
              <SelectValue placeholder='All events' />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value=''>All events</SelectItem>
              {data.target_events.map((event) => (
                <SelectItem key={event.id} value={event.id}>
                  {event.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}
      </PageHeader>
      {refused ? (
        <EmptyState
          icon={Presentation}
          title='Organisers only'
          description='Only chapter organisers can see demo submissions.'
        />
      ) : (
        <SubmissionList submissions={data?.submissions} />
      )}
    </Main>
  )
}

function SubmissionList({
  submissions,
}: {
  submissions: DemoSubmission[] | undefined
}) {
  if (!submissions) return <Skeleton className='h-48 w-full' />
  if (submissions.length === 0) {
    return (
      <EmptyState
        icon={Presentation}
        title='No demo submissions yet'
        description='Demo submissions will appear here as they come in.'
      />
    )
  }
  return (
    <div className='space-y-4'>
      <p className='text-sm text-muted-foreground'>
        {count(submissions.length, 'submission', 'submissions')}, newest first.
      </p>
      <ul className='grid gap-4'>
        {submissions.map((submission) => (
          <li key={submission.id}>
            <SubmissionCard submission={submission} />
          </li>
        ))}
      </ul>
    </div>
  )
}

function SubmissionCard({ submission }: { submission: DemoSubmission }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <Card>
      <CardContent className='py-5'>
        <div className='flex flex-wrap items-start justify-between gap-3'>
          <div className='min-w-0 flex-1'>
            <h3 className='font-semibold'>{submission.demo_title}</h3>
            <p className='text-sm text-muted-foreground'>
              by {submission.name}
              {submission.organisation && ` · ${submission.organisation}`}
            </p>
          </div>
          <div className='flex shrink-0 items-center gap-2'>
            <span className='rounded-full bg-muted px-3 py-1 text-xs font-medium'>
              {submission.target_event_label}
            </span>
          </div>
        </div>

        <div className='mt-3 grid gap-3 text-sm sm:grid-cols-2'>
          <div>
            <span className='font-medium'>Email: </span>
            <a
              className='text-primary underline'
              href={`mailto:${submission.email}`}
            >
              {submission.email}
            </a>
          </div>
          <div>
            <span className='font-medium'>Submitted: </span>
            <span className='text-muted-foreground'>
              {formatDateTime(submission.submitted_at)}
            </span>
          </div>
        </div>

        {submission.demo_url && (
          <div className='mt-3 text-sm'>
            <span className='font-medium'>Demo/Repo: </span>
            <a
              className='inline-flex items-center gap-1 text-primary underline'
              href={submission.demo_url}
              target='_blank'
              rel='noopener noreferrer'
            >
              {submission.demo_url}
              <ExternalLink className='size-3' aria-hidden='true' />
            </a>
          </div>
        )}

        <Button
          variant='ghost'
          size='sm'
          className='mt-3'
          onClick={() => setExpanded(!expanded)}
        >
          {expanded ? 'Show less' : 'Show full details'}
        </Button>

        {expanded && (
          <div className='mt-4 space-y-4 border-t pt-4'>
            <div>
              <h4 className='mb-1 text-sm font-medium'>
                What are they building?
              </h4>
              <p className='whitespace-pre-wrap text-sm text-muted-foreground'>
                {submission.description}
              </p>
            </div>
            {submission.notes && (
              <div>
                <h4 className='mb-1 text-sm font-medium'>Additional notes</h4>
                <p className='whitespace-pre-wrap text-sm text-muted-foreground'>
                  {submission.notes}
                </p>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
