import { z } from 'zod'
import { createFileRoute } from '@tanstack/react-router'
import { MessagesPage } from '@/features/messages'

const searchSchema = z.object({
  member: z.coerce.number().int().positive().optional().catch(undefined),
})

export const Route = createFileRoute('/_authenticated/messages')({
  validateSearch: searchSchema,
  component: MessagesPage,
})
