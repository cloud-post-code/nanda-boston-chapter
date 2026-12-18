import { cn } from '@/lib/utils'

type MainProps = React.HTMLAttributes<HTMLElement> & {
  /** Fill the viewport below the header instead of scrolling the page. */
  fixed?: boolean
}

export function Main({ fixed, className, ...props }: MainProps) {
  return (
    <main
      id='content'
      className={cn(
        fixed
          ? 'flex h-[calc(100svh-3.5rem)] flex-col overflow-hidden'
          : 'mx-auto w-full max-w-7xl px-4 py-6 sm:px-6 sm:py-8',
        className
      )}
      {...props}
    />
  )
}
