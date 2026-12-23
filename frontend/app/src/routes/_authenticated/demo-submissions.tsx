import { createFileRoute } from '@tanstack/react-router'
import { DemoSubmissionsPage } from '@/features/demo-submissions'

export const Route = createFileRoute('/_authenticated/demo-submissions')({
  component: DemoSubmissionsPage,
})
