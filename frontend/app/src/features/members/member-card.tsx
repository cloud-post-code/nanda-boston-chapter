import { Building2, MapPin } from 'lucide-react'
import { type ConnectionStatus, type PublicMember } from '@/lib/types'
import { getDisplayNameInitials } from '@/lib/utils'
import { Card, CardContent } from '@/components/ui/card'
import { Chips } from '@/components/chips'
import { MemberAction } from './member-action'

type MemberCardProps = {
  member: PublicMember
  status: ConnectionStatus
  /** Extra lines under the profile, e.g. why this member matched a need. */
  children?: React.ReactNode
  testId?: string
}

export function MemberCard(props: MemberCardProps) {
  const { member, status, children, testId = 'member-card' } = props
  return (
    <Card data-testid={testId} className='h-full py-5'>
      <CardContent className='flex h-full flex-col gap-3 px-5'>
        <div className='flex items-start gap-3'>
          <span
            aria-hidden='true'
            className='flex size-12 shrink-0 items-center justify-center rounded-full bg-brand-navy text-sm font-semibold text-brand-gold'
          >
            {getDisplayNameInitials(member.name)}
          </span>
          <div className='min-w-0'>
            <h3 className='font-semibold break-words'>
              {member.name}
              {status === 'you' && (
                <span className='ms-2 text-xs font-normal text-muted-foreground'>
                  (you)
                </span>
              )}
            </h3>
            {member.headline && (
              <p className='text-sm text-muted-foreground'>{member.headline}</p>
            )}
          </div>
        </div>
        {(member.organisation || member.location) && (
          <ul className='space-y-1 text-sm text-muted-foreground'>
            {member.organisation && (
              <li className='flex items-center gap-1.5'>
                <Building2 className='size-4 shrink-0' aria-hidden='true' />
                <span className='sr-only'>Organisation: </span>
                {member.organisation}
              </li>
            )}
            {member.location && (
              <li className='flex items-center gap-1.5'>
                <MapPin className='size-4 shrink-0' aria-hidden='true' />
                <span className='sr-only'>Location: </span>
                {member.location}
              </li>
            )}
          </ul>
        )}
        <div className='grow space-y-2'>
          <Chips label='Offers' items={member.offers} />
          <Chips label='Needs' items={member.needs} variant='outline' />
          {children}
        </div>
        <MemberAction member={member} status={status} />
      </CardContent>
    </Card>
  )
}
