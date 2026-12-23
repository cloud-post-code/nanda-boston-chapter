import {
  Bot,
  CalendarDays,
  ChartColumn,
  ClipboardList,
  Globe,
  MessageSquare,
  Presentation,
  Rocket,
  UserPlus,
  Users,
  UsersRound,
} from 'lucide-react'
import { type NavGroup } from './types'

export const navGroups: NavGroup[] = [
  {
    title: 'Main',
    items: [
      { title: 'Agent Hub', url: '/hub', icon: Bot },
      { title: 'Chapter', url: '/chapter', icon: Globe },
      { title: 'Members', url: '/members', icon: Users },
      { title: 'Startups', url: '/startups', icon: Rocket },
      { title: 'Events', url: '/events', icon: CalendarDays },
    ],
  },
  {
    title: 'Community',
    items: [
      { title: 'Groups', url: '/groups', icon: UsersRound },
      { title: 'Messages', url: '/messages', icon: MessageSquare },
      { title: 'Polls', url: '/polls', icon: ChartColumn },
      { title: 'Invites', url: '/invites', icon: UserPlus },
      { title: 'Submit Demo', url: '/submit-demo', icon: Presentation },
    ],
  },
]

/** Shown only to chapter organisers. */
export const adminNavGroup: NavGroup = {
  title: 'Organisers',
  items: [
    { title: 'Join requests', url: '/signups', icon: ClipboardList },
    { title: 'Demo submissions', url: '/demo-submissions', icon: Presentation },
  ],
}

/** Breadcrumb titles for every dashboard route. */
export const pageTitles: Record<string, string> = {
  '/profile': 'Profile',
  ...Object.fromEntries(
    [...navGroups, adminNavGroup].flatMap((group) =>
      group.items.map((item) => [item.url, item.title])
    )
  ),
}
