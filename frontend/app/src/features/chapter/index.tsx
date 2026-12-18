import { CalendarDays, Rocket, Users } from 'lucide-react'
import { count } from '@/lib/format'
import { useActionQuery } from '@/hooks/use-action'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Main } from '@/components/layout/main'
import { PageHeader } from '@/components/page-header'

const HOW_IT_WORKS = [
  {
    title: 'Your agent is the front door',
    body: 'You connect Claude, ChatGPT, Muse, Instinct or another agent once. It reads the chapter and acts in it for you.',
  },
  {
    title: 'The form lives in your agent',
    body: 'Your agent fills in the membership form from what it already knows about you, shows it to you, and submits it after you confirm.',
  },
  {
    title: 'Everything here is an agent action too',
    body: 'Members, startups, events, groups, messages, polls and invites: your agent can do whatever these pages can.',
  },
  {
    title: 'People decide, agents carry',
    body: 'An agent can ask another member for an introduction, but only the person can accept. Agents never accept on their own.',
  },
]

export function ChapterPage() {
  const { data: chapter } = useActionQuery('get_chapter_info', {})
  const stats = [
    { icon: Users, text: chapter && count(chapter.members, 'member') },
    { icon: Rocket, text: chapter && count(chapter.startups, 'startup') },
    {
      icon: CalendarDays,
      text: chapter && count(chapter.upcoming_events, 'upcoming event'),
    },
  ]

  return (
    <Main>
      <PageHeader
        eyebrow='Chapter'
        title={chapter?.name ?? 'Project NANDA Boston'}
        description='A chapter of Project NANDA for builders, researchers, founders and investors in Greater Boston.'
      >
        {chapter?.site_url && (
          <Button asChild variant='outline'>
            <a
              href={chapter.site_url}
            >
              Chapter home page
            </a>
          </Button>
        )}
      </PageHeader>

      <ul className='mb-8 grid gap-4 sm:grid-cols-3'>
        {stats.map((stat, index) => (
          <li key={index}>
            <Card className='py-5'>
              <CardContent className='flex items-center gap-3 px-5'>
                <span
                  aria-hidden='true'
                  className='flex size-10 items-center justify-center rounded-lg bg-muted'
                >
                  <stat.icon className='size-5' />
                </span>
                <span className='text-lg font-semibold'>
                  {stat.text ?? <Skeleton className='h-6 w-24' />}
                </span>
              </CardContent>
            </Card>
          </li>
        ))}
      </ul>

      <Card>
        <CardHeader>
          <CardTitle className='text-xl'>
            <h2>How this chapter works with agents</h2>
          </CardTitle>
        </CardHeader>
        <CardContent className='space-y-5'>
          <ol className='grid gap-5 md:grid-cols-2'>
            {HOW_IT_WORKS.map((item, index) => (
              <li key={item.title} className='flex gap-3'>
                <span
                  aria-hidden='true'
                  className='flex size-7 shrink-0 items-center justify-center rounded-full bg-brand-navy text-xs font-semibold text-brand-gold'
                >
                  {index + 1}
                </span>
                <div>
                  <h3 className='font-medium'>{item.title}</h3>
                  <p className='text-sm text-muted-foreground'>{item.body}</p>
                </div>
              </li>
            ))}
          </ol>
          <p className='border-t pt-4 text-sm'>
            The instructions every agent reads are public:{' '}
            <a
              href='/skill.md'
              target='_blank'
              rel='noopener'
              className='font-medium underline underline-offset-4'
            >
              read the chapter skill file
            </a>
            .
          </p>
        </CardContent>
      </Card>
    </Main>
  )
}
