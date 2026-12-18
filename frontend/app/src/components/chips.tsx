import { Badge } from '@/components/ui/badge'

type ChipsProps = {
  label: string
  items: string[]
  variant?: 'secondary' | 'outline'
}

/** A labelled row of short phrases, e.g. what a member offers. */
export function Chips({ label, items, variant = 'secondary' }: ChipsProps) {
  if (items.length === 0) return null
  return (
    <div className='flex flex-wrap items-baseline gap-1.5'>
      <span className='text-xs font-medium text-muted-foreground'>{label}</span>
      {items.map((item) => (
        <Badge
          key={item}
          variant={variant}
          className='max-w-full font-normal whitespace-normal'
        >
          {item}
        </Badge>
      ))}
    </div>
  )
}
