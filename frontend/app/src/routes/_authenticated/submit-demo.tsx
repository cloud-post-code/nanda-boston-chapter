import { createFileRoute } from '@tanstack/react-router'
import { SubmitDemoPage } from '@/features/submit-demo'

export const Route = createFileRoute('/_authenticated/submit-demo')({
  component: SubmitDemoPage,
})
