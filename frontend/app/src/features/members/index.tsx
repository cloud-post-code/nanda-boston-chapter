import { useState } from 'react'
import { Search, Users } from 'lucide-react'
import { useActionQuery } from '@/hooks/use-action'
import { Input } from '@/components/ui/input'
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { FindByNeed } from './find-by-need'
import { MemberCard } from './member-card'

export function MembersPage() {
  const [search, setSearch] = useState('')
  const { data } = useActionQuery('list_members', {})
  const needle = search.trim().toLowerCase()
  const shown = data?.members.filter((member) =>
    member.name.toLowerCase().includes(needle)
  )

  return (
    <Main>
      <PageHeader
        eyebrow='Community'
        title='Member directory'
        description={
          data && shown
            ? `Showing ${shown.length} of ${data.total} members`
            : 'Loading members…'
        }
      />

      <FindByNeed />

      <div className='relative mb-6 max-w-xl'>
        <Search
          className='pointer-events-none absolute start-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground'
          aria-hidden='true'
        />
        <Input
          type='search'
          aria-label='Search members by name'
          placeholder='Search members by name…'
          className='ps-9'
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      </div>

      {!shown ? (
        <CardGridSkeleton />
      ) : shown.length === 0 ? (
        <EmptyState
          icon={Users}
          title='No members match that name'
          description='Try a shorter search, or use "Find by need" above.'
        />
      ) : (
        <ul className='grid gap-4 md:grid-cols-2 xl:grid-cols-3'>
          {shown.map((member) => (
            <li key={member.id}>
              <MemberCard member={member} status={member.connection_status} />
            </li>
          ))}
        </ul>
      )}
    </Main>
  )
}
