import { useState } from 'react'
import { Plus, Rocket, TrendingUp } from 'lucide-react'
import { count } from '@/lib/format'
import {
  FUNDING_LABELS,
  FUNDING_STATUSES,
  STAGE_LABELS,
  STARTUP_STAGES,
  type Startup,
  type StartupFilters,
} from '@/lib/types'
import { useActionQuery } from '@/hooks/use-action'
import { useDebouncedValue } from '@/hooks/use-debounced-value'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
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
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { EmptyState } from '@/components/empty-state'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'
import { StartupCard } from './startup-card'
import { StartupDialog } from './startup-dialog'

const ALL = 'all'

type Filters = {
  stage: string
  funding: string
  technology: string
  seeking: boolean
}

const NO_FILTERS: Filters = {
  stage: ALL,
  funding: ALL,
  technology: '',
  seeking: false,
}

function toInput(filters: Filters, technology: string): StartupFilters {
  return {
    ...(filters.stage !== ALL && { stage: filters.stage }),
    ...(filters.funding !== ALL && { funding_status: filters.funding }),
    ...(technology && { technology }),
    ...(filters.seeking && { seeking_investment: true }),
  }
}

export function StartupsPage() {
  const [filters, setFilters] = useState<Filters>(NO_FILTERS)
  const [editing, setEditing] = useState<Startup | 'new' | null>(null)
  const technology = useDebouncedValue(filters.technology.trim())
  const input = toInput(filters, technology)
  const { data } = useActionQuery('list_startups', input)
  const filtered = Object.keys(input).length > 0
  const patch = (change: Partial<Filters>) =>
    setFilters((current) => ({ ...current, ...change }))

  return (
    <Main>
      <PageHeader
        eyebrow='Community directory'
        title='Startups'
        description='Explore teams building across the chapter.'
      >
        <Button onClick={() => setEditing('new')}>
          <Plus aria-hidden='true' />
          Register a startup
        </Button>
      </PageHeader>

      <FilterBar filters={filters} onChange={patch} />

      <p className='mb-4 text-muted-foreground' aria-live='polite'>
        {data ? (
          <>
            <span className='font-semibold text-foreground'>{data.total}</span>{' '}
            {data.total === 1 ? 'startup' : 'startups'}
          </>
        ) : (
          'Loading startups…'
        )}
      </p>

      {!data ? (
        <CardGridSkeleton />
      ) : data.startups.length === 0 ? (
        filtered ? (
          <EmptyState title='No startups found matching your filters.'>
            <Button variant='ghost' onClick={() => setFilters(NO_FILTERS)}>
              Clear all filters
            </Button>
          </EmptyState>
        ) : (
          <EmptyState
            icon={Rocket}
            title='No startups yet'
            description='Register yours, or ask your agent to do it for you.'
          />
        )
      ) : (
        <ul
          className='grid gap-4 md:grid-cols-2 xl:grid-cols-3'
          aria-label={count(data.total, 'startup')}
        >
          {data.startups.map((startup) => (
            <li key={startup.id}>
              <StartupCard
                startup={startup}
                onEdit={() => setEditing(startup)}
              />
            </li>
          ))}
        </ul>
      )}

      {editing && (
        <StartupDialog
          startup={editing === 'new' ? null : editing}
          onClose={() => setEditing(null)}
        />
      )}
    </Main>
  )
}

type FilterBarProps = {
  filters: Filters
  onChange: (change: Partial<Filters>) => void
}

function FilterBar({ filters, onChange }: FilterBarProps) {
  return (
    <Card className='mb-6 py-4'>
      <CardContent className='flex flex-wrap items-center gap-3 px-4'>
        <Select
          value={filters.stage}
          onValueChange={(stage) => onChange({ stage })}
        >
          <SelectTrigger aria-label='Stage' className='w-full sm:w-44'>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>All Stages</SelectItem>
            {STARTUP_STAGES.map((stage) => (
              <SelectItem key={stage} value={stage}>
                {STAGE_LABELS[stage]}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select
          value={filters.funding}
          onValueChange={(funding) => onChange({ funding })}
        >
          <SelectTrigger aria-label='Funding status' className='w-full sm:w-52'>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>All Funding Status</SelectItem>
            {FUNDING_STATUSES.map((status) => (
              <SelectItem key={status} value={status}>
                {FUNDING_LABELS[status]}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Input
          aria-label='Technology'
          placeholder='Technology, e.g. MCP'
          className='w-full sm:w-52'
          value={filters.technology}
          onChange={(event) => onChange({ technology: event.target.value })}
        />
        <div className='flex items-center gap-2 sm:ms-auto'>
          <Switch
            id='seeking-investment'
            checked={filters.seeking}
            onCheckedChange={(seeking) => onChange({ seeking })}
          />
          <Label htmlFor='seeking-investment'>
            <TrendingUp className='size-4 text-success' aria-hidden='true' />
            Seeking Investment
          </Label>
        </div>
      </CardContent>
    </Card>
  )
}
