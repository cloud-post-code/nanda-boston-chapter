import { ExternalLink, Pencil, TrendingUp } from 'lucide-react'
import { FUNDING_LABELS, STAGE_LABELS, type Startup } from '@/lib/types'
import { useSession } from '@/context/session-context'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Chips } from '@/components/chips'

type Props = {
  startup: Startup
  onEdit: () => void
}

export function StartupCard({ startup, onEdit }: Props) {
  const { member } = useSession()
  const isOwner = startup.owner.id === member.id
  return (
    <Card data-testid='startup-card' className='h-full py-5'>
      <CardContent className='flex h-full flex-col gap-3 px-5'>
        <div className='flex items-start justify-between gap-2'>
          <div className='min-w-0'>
            <h3 className='font-semibold break-words'>{startup.name}</h3>
            {startup.tagline && (
              <p className='text-sm text-muted-foreground'>{startup.tagline}</p>
            )}
          </div>
          {isOwner && (
            <Button variant='outline' size='sm' onClick={onEdit}>
              <Pencil aria-hidden='true' />
              Edit
            </Button>
          )}
        </div>
        <div className='flex flex-wrap gap-1.5'>
          {startup.stage && (
            <Badge variant='secondary'>{STAGE_LABELS[startup.stage]}</Badge>
          )}
          {startup.funding_status && (
            <Badge variant='outline'>
              {FUNDING_LABELS[startup.funding_status]}
            </Badge>
          )}
          {startup.seeking_investment && (
            <Badge className='bg-success/15 text-success'>
              <TrendingUp aria-hidden='true' />
              Seeking investment
            </Badge>
          )}
        </div>
        {startup.description && (
          <p className='text-sm whitespace-pre-line'>{startup.description}</p>
        )}
        <div className='grow'>
          <Chips label='Tech' items={startup.technologies} variant='outline' />
        </div>
        <div className='flex flex-wrap items-center justify-between gap-2 text-sm text-muted-foreground'>
          <span>Registered by {isOwner ? 'you' : startup.owner.name}</span>
          {startup.website_url && (
            <a
              href={startup.website_url}
              target='_blank'
              rel='noopener noreferrer'
              className='inline-flex items-center gap-1 rounded-sm font-medium text-foreground underline-offset-4 outline-none hover:underline focus-visible:ring-[3px] focus-visible:ring-ring/50'
            >
              Website
              <ExternalLink className='size-3.5' aria-hidden='true' />
              <span className='sr-only'>(opens in a new tab)</span>
            </a>
          )}
        </div>
      </CardContent>
    </Card>
  )
}
