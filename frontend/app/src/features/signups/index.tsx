import { ClipboardList } from 'lucide-react'
import { ApiError } from '@/lib/api'
import { count, formatDateTime } from '@/lib/format'
import { type JoinRequest } from '@/lib/types'
import { useActionQuery } from '@/hooks/use-action'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { CopyButton } from '@/components/copy-button'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { toCsv } from './csv'

/** Organisers only: people who left their name and email on the public site. */
export function JoinRequestsPage() {
  const { data, error } = useActionQuery('list_join_requests', {})
  const refused = error instanceof ApiError && error.code === 'admin_only'
  return (
    <Main>
      <PageHeader
        eyebrow='Organisers'
        title='Join requests'
        description='People who joined the chapter from the public site. They have no account or login.'
      >
        {data && data.count > 0 && (
          <CopyButton text={toCsv(data.requests)} label='Copy as CSV' />
        )}
      </PageHeader>
      {refused ? (
        <EmptyState
          icon={ClipboardList}
          title='Organisers only'
          description='Only chapter organisers can see who has joined.'
        />
      ) : (
        <RequestList requests={data?.requests} />
      )}
    </Main>
  )
}

function RequestList({ requests }: { requests: JoinRequest[] | undefined }) {
  if (!requests) return <Skeleton className='h-48 w-full' />
  if (requests.length === 0) {
    return (
      <EmptyState
        icon={ClipboardList}
        title='Nobody has joined yet'
        description='New people appear here as soon as they submit the join form.'
      />
    )
  }
  return (
    <Card>
      <CardContent className='overflow-x-auto'>
        <p className='mb-3 text-sm text-muted-foreground'>
          {count(requests.length, 'person', 'people')}, newest first.
        </p>
        <table className='w-full text-left text-sm'>
          <thead className='border-b text-muted-foreground'>
            <tr>
              <th scope='col' className='py-2 pr-4 font-medium'>
                Name
              </th>
              <th scope='col' className='py-2 pr-4 font-medium'>
                Email
              </th>
              <th scope='col' className='py-2 font-medium'>
                Joined
              </th>
            </tr>
          </thead>
          <tbody>
            {requests.map((request) => (
              <tr key={request.email} className='border-b last:border-0'>
                <td className='py-2 pr-4 font-medium'>{request.name}</td>
                <td className='py-2 pr-4'>
                  <a className='underline' href={`mailto:${request.email}`}>
                    {request.email}
                  </a>
                </td>
                <td className='py-2 whitespace-nowrap text-muted-foreground'>
                  {formatDateTime(request.joined_at)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </CardContent>
    </Card>
  )
}
