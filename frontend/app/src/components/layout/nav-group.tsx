import { Link, useLocation } from '@tanstack/react-router'
import { Lock } from 'lucide-react'
import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from '@/components/ui/sidebar'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { type NavGroup as NavGroupProps, type NavItem } from './types'

const LOCKED_HINT = 'Connect your agent to unlock'

type Props = NavGroupProps & {
  /** True until the member has a connected agent. Only "/" stays open. */
  locked: boolean
}

export function NavGroup({ title, items, locked }: Props) {
  const pathname = useLocation({ select: (location) => location.pathname })
  return (
    <SidebarGroup>
      <SidebarGroupLabel>{title}</SidebarGroupLabel>
      <SidebarMenu>
        {items.map((item) =>
          locked && item.url !== '/' ? (
            <LockedItem key={item.url} item={item} />
          ) : (
            <OpenItem
              key={item.url}
              item={item}
              isActive={pathname === item.url}
            />
          )
        )}
      </SidebarMenu>
    </SidebarGroup>
  )
}

function OpenItem({ item, isActive }: { item: NavItem; isActive: boolean }) {
  const { setOpenMobile } = useSidebar()
  return (
    <SidebarMenuItem>
      <SidebarMenuButton asChild isActive={isActive} tooltip={item.title}>
        <Link
          to={item.url}
          aria-current={isActive ? 'page' : undefined}
          onClick={() => setOpenMobile(false)}
        >
          <item.icon />
          <span>{item.title}</span>
        </Link>
      </SidebarMenuButton>
    </SidebarMenuItem>
  )
}

function LockedItem({ item }: { item: NavItem }) {
  return (
    <SidebarMenuItem>
      <Tooltip>
        <TooltipTrigger asChild>
          <SidebarMenuButton
            aria-disabled='true'
            data-locked='true'
            onClick={(event) => event.preventDefault()}
            className='cursor-not-allowed hover:bg-transparent active:bg-transparent aria-disabled:pointer-events-auto aria-disabled:opacity-60'
          >
            <item.icon />
            <span>{item.title}</span>
            <Lock className='ms-auto size-3.5!' aria-hidden='true' />
            <span className='sr-only'>({LOCKED_HINT})</span>
          </SidebarMenuButton>
        </TooltipTrigger>
        <TooltipContent side='right'>{LOCKED_HINT}</TooltipContent>
      </Tooltip>
    </SidebarMenuItem>
  )
}
