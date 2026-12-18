import { createFileRoute } from '@tanstack/react-router'
import { AgentHubPage } from '@/features/agent-hub'

export const Route = createFileRoute('/_authenticated/hub')({
  component: AgentHubPage,
})
