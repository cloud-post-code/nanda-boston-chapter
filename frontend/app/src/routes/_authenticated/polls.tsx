import { createFileRoute } from '@tanstack/react-router'
import { PollsPage } from '@/features/polls'

export const Route = createFileRoute('/_authenticated/polls')({
  component: PollsPage,
})
