import { Link } from '@tanstack/react-router'
import { LogOut, Moon, Sun } from 'lucide-react'
import { getDisplayNameInitials } from '@/lib/utils'
import { useSession } from '@/context/session-context'
import { useTheme } from '@/context/theme-provider'
import { useSignOut } from '@/hooks/use-session'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarRail,
  SidebarSeparator,
  useSidebar,
} from '@/components/ui/sidebar'
import { adminNavGroup, navGroups } from './nav-data'
import { NavGroup } from './nav-group'

export function AppSidebar() {
  const { agent_ready: agentReady, member } = useSession()
  const groups =
    member.role === 'admin' ? [...navGroups, adminNavGroup] : navGroups
  return (
    <Sidebar collapsible='icon'>
      <SidebarHeader>
        <LogoCard />
      </SidebarHeader>
      <SidebarSeparator className='mx-0' />
      <SidebarContent>
        {groups.map((group) => (
          <NavGroup key={group.title} {...group} locked={!agentReady} />
        ))}
      </SidebarContent>
      <SidebarSeparator className='mx-0' />
      <SidebarFooter>
        <FooterMenu />
      </SidebarFooter>
      <SidebarRail />
    </Sidebar>
  )
}

/** The NANDA marks are gold on transparent, so they always sit on navy. */
function LogoCard() {
  return (
    <Link
      to='/hub'
      aria-label='Project NANDA Boston, Agent Hub'
      className='flex items-center justify-center rounded-xl border border-white/10 bg-brand-navy px-4 py-3 outline-none group-data-[collapsible=icon]:rounded-md group-data-[collapsible=icon]:p-1 focus-visible:ring-[3px] focus-visible:ring-ring/50'
    >
      <span className='flex flex-col items-center gap-1 group-data-[collapsible=icon]:hidden'>
        <img
          src='/nanda-wordmark.svg'
          alt='Project NANDA'
          className='h-12 w-auto'
        />
        <span className='text-[0.65rem] font-medium tracking-[0.2em] text-white/80 uppercase'>
          Boston chapter
        </span>
      </span>
      <img
        src='/nanda-icon.svg'
        alt=''
        className='hidden size-6 group-data-[collapsible=icon]:block'
      />
    </Link>
  )
}

function FooterMenu() {
  const { member } = useSession()
  const { resolvedTheme, setTheme } = useTheme()
  const { setOpenMobile } = useSidebar()
  const signOut = useSignOut()
  const isDark = resolvedTheme === 'dark'
  const themeLabel = isDark ? 'Light Mode' : 'Dark Mode'
  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <SidebarMenuButton
          tooltip={themeLabel}
          onClick={() => setTheme(isDark ? 'light' : 'dark')}
        >
          {isDark ? <Sun /> : <Moon />}
          <span>{themeLabel}</span>
        </SidebarMenuButton>
      </SidebarMenuItem>
      <SidebarMenuItem>
        <SidebarMenuButton
          asChild
          size='lg'
          tooltip='Your profile'
          className='group-data-[collapsible=icon]:p-0!'
        >
          <Link to='/profile' onClick={() => setOpenMobile(false)}>
            <span
              aria-hidden='true'
              className='flex size-8 shrink-0 items-center justify-center rounded-full bg-brand-navy text-xs font-semibold text-brand-gold'
            >
              {getDisplayNameInitials(member.name)}
            </span>
            <span className='grid min-w-0 flex-1 text-start leading-tight'>
              <span className='truncate font-semibold'>{member.name}</span>
              <span className='truncate text-xs text-muted-foreground'>
                {member.email}
              </span>
            </span>
          </Link>
        </SidebarMenuButton>
      </SidebarMenuItem>
      <SidebarMenuItem>
        <SidebarMenuButton
          tooltip='Logout'
          disabled={signOut.isPending}
          onClick={() => signOut.mutate()}
        >
          <LogOut />
          <span>Logout</span>
        </SidebarMenuButton>
      </SidebarMenuItem>
    </SidebarMenu>
  )
}
