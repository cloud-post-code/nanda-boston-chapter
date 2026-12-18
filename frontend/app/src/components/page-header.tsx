type PageHeaderProps = {
  eyebrow?: string
  title: string
  description?: React.ReactNode
  children?: React.ReactNode
}

/** Eyebrow, h1 and sub-line, with the page's main action on the right. */
export function PageHeader(props: PageHeaderProps) {
  const { eyebrow, title, description, children } = props
  return (
    <div className='mb-6 flex flex-wrap items-end justify-between gap-4'>
      <div className='min-w-0'>
        {eyebrow && (
          <p className='mb-1 text-xs font-semibold tracking-[0.2em] text-foreground/80 uppercase'>
            {eyebrow}
          </p>
        )}
        <h1 className='text-3xl font-bold tracking-tight text-balance'>
          {title}
        </h1>
        {description && (
          <p className='mt-1 text-muted-foreground'>{description}</p>
        )}
      </div>
      {children && <div className='flex shrink-0 gap-2'>{children}</div>}
    </div>
  )
}
