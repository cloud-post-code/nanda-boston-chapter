import { useId, useState } from 'react'
import { Sparkles } from 'lucide-react'
import { useActionQuery } from '@/hooks/use-action'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { CardGridSkeleton } from '@/components/card-grid-skeleton'
import { MemberCard } from './member-card'

/** Describe what you need; the chapter ranks members who can help. */
export function FindByNeed() {
  const inputId = useId()
  const [draft, setDraft] = useState('')
  const [need, setNeed] = useState('')
  const { data, isFetching } = useActionQuery(
    'find_matches',
    { need },
    { enabled: need !== '' }
  )

  return (
    <Card className='mb-6 py-5'>
      <CardContent className='space-y-4 px-5'>
        <form
          className='grid gap-1.5'
          onSubmit={(event) => {
            event.preventDefault()
            setNeed(draft.trim())
          }}
        >
          <Label htmlFor={inputId} className='text-base font-semibold'>
            <Sparkles className='size-4' aria-hidden='true' />
            Find by need
          </Label>
          <p className='text-sm text-muted-foreground'>
            Say what you are looking for. Members are ranked by what they offer.
          </p>
          <div className='flex flex-wrap gap-2'>
            <Input
              id={inputId}
              className='min-w-0 flex-1 basis-60'
              placeholder='e.g. someone who has raised a seed round'
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
            />
            <Button type='submit' disabled={!draft.trim() || isFetching}>
              Find matches
            </Button>
            {need && (
              <Button
                type='button'
                variant='ghost'
                onClick={() => {
                  setNeed('')
                  setDraft('')
                }}
              >
                Clear
              </Button>
            )}
          </div>
        </form>

        {need !== '' && (
          <div aria-live='polite'>
            {!data ? (
              <CardGridSkeleton count={3} />
            ) : data.matches.length === 0 ? (
              <p className='text-sm text-muted-foreground'>
                No member's profile matches "{data.need}". Try other words.
              </p>
            ) : (
              <ol className='grid gap-4 md:grid-cols-2 xl:grid-cols-3'>
                {data.matches.map((match, index) => (
                  <li key={match.member.id}>
                    <MemberCard
                      member={match.member}
                      status={match.connection_status}
                      testId='match-result'
                    >
                      <div className='flex flex-wrap items-baseline gap-1.5'>
                        <span className='text-xs font-medium text-muted-foreground'>
                          #{index + 1} · matched
                        </span>
                        {match.matched_terms.map((term) => (
                          <Badge
                            key={term}
                            className='bg-brand-gold/25 font-normal text-foreground'
                          >
                            {term}
                          </Badge>
                        ))}
                        <span className='text-xs text-muted-foreground'>
                          in {match.matched_in.join(', ')}
                        </span>
                      </div>
                    </MemberCard>
                  </li>
                ))}
              </ol>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
