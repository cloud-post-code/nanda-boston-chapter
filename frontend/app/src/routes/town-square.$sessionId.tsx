import { createFileRoute } from '@tanstack/react-router'
import { TownSquarePage } from '@/features/town-square'

export const Route = createFileRoute('/town-square/$sessionId')({
  component: function TownSquareRoute() {
    const { sessionId } = Route.useParams()
    return <TownSquarePage sessionId={sessionId} />
  },
})
