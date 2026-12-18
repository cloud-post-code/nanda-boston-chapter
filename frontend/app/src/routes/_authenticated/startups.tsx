import { createFileRoute } from '@tanstack/react-router'
import { StartupsPage } from '@/features/startups'

export const Route = createFileRoute('/_authenticated/startups')({
  component: StartupsPage,
})
