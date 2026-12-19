/** Shapes returned by the member app API. See docs/API.md. */

export type Member = {
  id: number
  name: string
  email: string
  role: string
  headline: string
  organisation: string
  location: string
  bio: string
  linkedin_url: string
  website_url: string
  interests: string[]
  offers: string[]
  needs: string[]
  joined_at: string
  profile_completed_at: string | null
}

export type Session = {
  member: Member
  agent_ready: boolean
}

export type SignUpInput = {
  name: string
  email: string
  password: string
  invite_code?: string
}

export type SignInInput = {
  email: string
  password: string
}

// ---- Agent hub -------------------------------------------------------------

export type ProviderId = 'claude' | 'chatgpt' | 'muse' | 'instinct' | 'other'

export type Provider = {
  id: ProviderId
  name: string
  launch_url: string | null
  connect: 'connector' | 'prompt'
  steps: string[]
}

type HubPrompt = {
  id: string
  title: string
  description: string
  prompt: string
}

export type AgentConnection = {
  id: number
  label: string
  platform: string
  agent_name: string
  nanda_address: string
  nanda_verified_at: string | null
  chapter_agent_id: string
  status: 'pending' | 'active'
  token_hint: string
  created_at: string
  connected_at: string | null
  last_seen_at: string | null
}

export type AgentHub = {
  agent_ready: boolean
  connections: AgentConnection[]
  providers: Provider[]
  prompts: HubPrompt[]
  skill_url: string
  nanda_index_skill_url: string
}

export type CreateConnectionInput = {
  label?: string
  platform?: string
}

export type CreatedConnection = {
  connection: AgentConnection
  token: string
  mcp_url: string
  skill_url: string
  connector_prompt: string
  paste_prompt: string
}

// ---- Directory -------------------------------------------------------------

export type ConnectionStatus =
  'none' | 'requested_by_you' | 'requested_you' | 'connected' | 'you'

type MemberBrief = {
  id: number
  name: string
  headline: string
  organisation: string
}

export type PublicMember = Omit<
  Member,
  'email' | 'role' | 'profile_completed_at'
>

type DirectoryMember = PublicMember & {
  connection_status: ConnectionStatus
}

type MemberMatch = {
  score: number
  matched_terms: string[]
  matched_in: string[]
  connection_status: ConnectionStatus
  member: PublicMember
}

export type Introduction = {
  connection_id: number
  direction: 'incoming' | 'outgoing'
  status: 'pending' | 'accepted' | 'declined'
  note: string
  reply: string
  requested_via_agent: boolean
  requested_at: string
  member: MemberBrief
}

// ---- Startups --------------------------------------------------------------

export const STARTUP_STAGES = [
  'idea',
  'pre-seed',
  'seed',
  'series-a',
  'growth',
] as const
export type StartupStage = (typeof STARTUP_STAGES)[number] | ''
export const STAGE_LABELS: Record<Exclude<StartupStage, ''>, string> = {
  idea: 'Idea',
  'pre-seed': 'Pre-seed',
  seed: 'Seed',
  'series-a': 'Series A',
  growth: 'Growth',
}

export const FUNDING_STATUSES = [
  'bootstrapped',
  'angel',
  'venture',
  'grant',
] as const
export type FundingStatus = (typeof FUNDING_STATUSES)[number] | ''
export const FUNDING_LABELS: Record<Exclude<FundingStatus, ''>, string> = {
  bootstrapped: 'Bootstrapped',
  angel: 'Angel',
  venture: 'Venture',
  grant: 'Grant',
}

export type Startup = {
  id: number
  name: string
  tagline: string
  description: string
  stage: StartupStage
  technologies: string[]
  funding_status: FundingStatus
  seeking_investment: boolean
  website_url: string
  owner: MemberBrief
  created_at: string
}

export type StartupInput = {
  name: string
  tagline?: string
  description?: string
  stage?: StartupStage
  technologies?: string[]
  funding_status?: FundingStatus
  seeking_investment?: boolean
  website_url?: string
}

export type StartupFilters = {
  stage?: string
  technology?: string
  funding_status?: string
  seeking_investment?: boolean
}

// ---- Events, groups, polls, invites ---------------------------------------

export type RsvpStatus = 'going' | 'maybe' | 'not_going'

export type ChapterEvent = {
  id: number
  title: string
  description: string
  starts_at: string
  ends_at: string | null
  location: string
  url: string
  creator_id: number
  rsvp_counts: Partial<Record<RsvpStatus, number>>
  my_rsvp: RsvpStatus | null
}

type EventInput = {
  title: string
  starts_at: string
  ends_at?: string
  description?: string
  location?: string
  url?: string
}

export type Group = {
  id: number
  name: string
  description: string
  members: number
  joined: boolean
  creator_id: number
}

type PollOption = {
  index: number
  text: string
  votes: number
}

export type Poll = {
  id: number
  question: string
  options: PollOption[]
  total_votes: number
  my_vote: number | null
  closes_at: string | null
  closed: boolean
  creator_id: number
}

export type Invite = {
  id: number
  email: string
  name: string
  message: string
  status: string
  join_url: string
  sent_at: string
}

// ---- Messages --------------------------------------------------------------

export type Message = {
  id: number
  from_you: boolean
  body: string
  via_agent: boolean
  sent_at: string
  read: boolean
}

export type Conversation = {
  member: MemberBrief
  last_message: Message
  unread: number
}

export type Thread = {
  member: MemberBrief
  can_reply: boolean
  messages: Message[]
}

export type Inbox = {
  introduction_requests: Introduction[]
  unread_messages: (Message & { from: MemberBrief })[]
  nothing_waiting: boolean
}

type DashboardSummary = {
  connections: number
  pending_requests: number
  unread_messages: number
  upcoming_events: number
}

type ChapterInfo = {
  id: string
  name: string
  site_url: string | null
  dashboard_url: string | null
  chapter_node_url: string | null
  nanda_index_skill_url: string | null
  members: number
  startups: number
  upcoming_events: number
}

export type ProfileInput = Partial<
  Pick<
    Member,
    | 'name'
    | 'headline'
    | 'organisation'
    | 'location'
    | 'bio'
    | 'interests'
    | 'offers'
    | 'needs'
    | 'linkedin_url'
    | 'website_url'
  >
>

// ---- Action registry -------------------------------------------------------

type Empty = Record<string, never>

/** Every action the dashboard calls: its input and its result. */
export type JoinRequest = {
  name: string
  email: string
  source: string
  joined_at: string
}

type ActionMap = {
  whoami: { input: Empty; output: Session }
  get_chapter_info: { input: Empty; output: ChapterInfo }
  dashboard_summary: { input: Empty; output: DashboardSummary }
  check_inbox: { input: Empty; output: Inbox }
  update_profile: { input: ProfileInput; output: Session }

  list_members: {
    input: { query?: string; limit?: number }
    output: { total: number; members: DirectoryMember[] }
  }
  find_matches: {
    input: { need: string; limit?: number }
    output: { need: string; matches: MemberMatch[] }
  }
  request_introduction: {
    input: { member_id: number; note?: string }
    output: Introduction
  }
  respond_to_introduction: {
    input: { connection_id: number; accept: boolean; reply?: string }
    output: Introduction
  }
  list_connections: {
    input: Empty
    output: {
      connected: Introduction[]
      incoming: Introduction[]
      outgoing: Introduction[]
    }
  }

  list_startups: {
    input: StartupFilters
    output: { total: number; startups: Startup[] }
  }
  register_startup: { input: StartupInput; output: Startup }
  update_startup: {
    input: Partial<StartupInput> & { startup_id: number }
    output: Startup
  }

  list_events: {
    input: { include_past?: boolean }
    output: { total: number; events: ChapterEvent[] }
  }
  create_event: { input: EventInput; output: ChapterEvent }
  rsvp_event: {
    input: { event_id: number; status: RsvpStatus }
    output: ChapterEvent
  }

  list_groups: { input: Empty; output: { total: number; groups: Group[] } }
  create_group: {
    input: { name: string; description?: string }
    output: Group
  }
  join_group: { input: { group_id: number }; output: Group }
  leave_group: { input: { group_id: number }; output: Group }

  list_polls: { input: Empty; output: { total: number; polls: Poll[] } }
  create_poll: {
    input: { question: string; options: string[]; closes_at?: string }
    output: Poll
  }
  vote_poll: {
    input: { poll_id: number; option_index: number }
    output: Poll
  }

  send_invite: {
    input: { email: string; name?: string; message?: string }
    output: Invite
  }
  list_invites: {
    input: Empty
    output: {
      sent: number
      accepted: number
      pending: number
      invites: Invite[]
    }
  }

  list_join_requests: {
    input: Empty
    output: { count: number; requests: JoinRequest[] }
  }

  list_conversations: {
    input: Empty
    output: { conversations: Conversation[] }
  }
  get_conversation: { input: { member_id: number }; output: Thread }
  send_message: {
    input: { member_id: number; body: string }
    output: { to: MemberBrief; message: Message }
  }
}

export type ActionName = keyof ActionMap
export type ActionInput<K extends ActionName> = ActionMap[K]['input']
export type ActionOutput<K extends ActionName> = ActionMap[K]['output']

// ---- Town Square -----------------------------------------------------------

export type TownParticipant = {
  id: number
  name: string
  persona: string
  bio: string
  interests: string[]
  offers: string[]
  needs: string[]
  room_number: number | null
  room_reason: string
}

export type TownMessage = {
  id: number
  message_id: string
  sender_name: string
  sender_id: number | null
  kind: 'chat' | 'intro' | 'system' | 'proposal'
  body: string
  body_json: Record<string, unknown> | null
  created_at: string
}

export type TownRoom = {
  room_number: number
  max_size: number
  occupants: { id: number; name: string; reason: string }[]
  is_full: boolean
  meet_link: string
}

export type TownSessionState = {
  id: number
  title: string
  status: 'setup' | 'open' | 'running' | 'locked'
  phase: 'idle' | 'intro' | 'negotiate' | 'nudge' | 'locked'
  phase_deadline_at: string | null
  room_count: number
  room_max_size: number
  participants: TownParticipant[]
  participant_count: number
  rooms: TownRoom[]
  messages: TownMessage[]
  created_at: string
  started_at: string | null
  locked_at: string | null
}
