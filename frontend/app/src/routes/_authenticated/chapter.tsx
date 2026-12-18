import { createFileRoute } from '@tanstack/react-router'
import { ChapterPage } from '@/features/chapter'

export const Route = createFileRoute('/_authenticated/chapter')({
  component: ChapterPage,
})
