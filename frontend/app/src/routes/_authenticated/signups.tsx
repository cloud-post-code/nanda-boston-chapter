import { createFileRoute } from '@tanstack/react-router'
import { JoinRequestsPage } from '@/features/signups'

export const Route = createFileRoute('/_authenticated/signups')({
  component: JoinRequestsPage,
})
