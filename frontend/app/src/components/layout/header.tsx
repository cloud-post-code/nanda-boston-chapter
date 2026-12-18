import { useLocation } from '@tanstack/react-router'
import { ChevronRight, House } from 'lucide-react'
import { Separator } from '@/components/ui/separator'
import { SidebarTrigger } from '@/components/ui/sidebar'
import { pageTitles } from './nav-data'

export function Header() {
  const pathname = useLocation({ select: (location) => location.pathname })
  const title = pageTitles[pathname] ?? 'Page'
  return (
    <header className='sticky top-0 z-40 flex h-14 items-center gap-3 border-b bg-background/90 px-4 backdrop-blur'>
      <SidebarTrigger variant='outline' className='max-md:scale-110' />
      <Separator orientation='vertical' className='h-6!' />
      <nav aria-label='Breadcrumb' className='min-w-0'>
        <ol className='flex items-center gap-2 text-sm'>
          <li>
            {/* The landing page is outside the dashboard: a full page load. */}
            <a
              href='/'
              data-testid='home-link'
              className='flex items-center gap-1.5 rounded-sm text-muted-foreground outline-none hover:text-foreground focus-visible:ring-[3px] focus-visible:ring-ring/50'
            >
              <House className='size-4' aria-hidden='true' />
              Home
            </a>
          </li>
          <li aria-hidden='true'>
            <ChevronRight className='size-3.5 text-muted-foreground' />
          </li>
          <li aria-current='page' className='truncate font-medium'>
            {title}
          </li>
        </ol>
      </nav>
    </header>
  )
}
