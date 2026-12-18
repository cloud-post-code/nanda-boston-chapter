import { cn } from '@/lib/utils'
import { Skeleton } from '@/components/ui/skeleton'

type Props = {
  count?: number
  className?: string
  itemClassName?: string
}

/** Placeholder cards while a list loads. */
export function CardGridSkeleton(props: Props) {
  const { count = 6, className, itemClassName } = props
  return (
    <div
      aria-busy='true'
      aria-label='Loading'
      className={cn('grid gap-4 sm:grid-cols-2 xl:grid-cols-3', className)}
    >
      {Array.from({ length: count }, (_, index) => (
        <Skeleton
          key={index}
          className={cn('h-36 rounded-xl', itemClassName)}
        />
      ))}
    </div>
  )
}
