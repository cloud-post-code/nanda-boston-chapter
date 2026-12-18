import { type LucideIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

type EmptyStateProps = {
  icon?: LucideIcon
  title: string
  description?: string
  className?: string
  children?: React.ReactNode
}

export function EmptyState(props: EmptyStateProps) {
  const { icon: Icon, title, description, className, children } = props
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center gap-2 px-6 py-14 text-center',
        className
      )}
    >
      {Icon && (
        <Icon
          className='mb-2 size-12 text-muted-foreground/70'
          strokeWidth={1.5}
          aria-hidden='true'
        />
      )}
      <p className='text-lg font-semibold'>{title}</p>
      {description && <p className='text-muted-foreground'>{description}</p>}
      {children && <div className='mt-3'>{children}</div>}
    </div>
  )
}
