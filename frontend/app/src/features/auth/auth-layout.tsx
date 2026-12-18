type AuthLayoutProps = {
  children: React.ReactNode
}

/** Sign-in and sign-up: the navy NANDA panel beside (or above) the form. */
export function AuthLayout({ children }: AuthLayoutProps) {
  return (
    <div className='grid min-h-svh lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]'>
      <aside className='flex flex-col justify-between gap-8 bg-brand-navy px-6 py-8 text-white sm:px-10 lg:py-12'>
        <a
          href='/'
          aria-label='Project NANDA Boston, chapter home page'
          className='self-start rounded-sm outline-none focus-visible:ring-[3px] focus-visible:ring-white/60'
        >
          <img
            src='/nanda-wordmark.svg'
            alt='Project NANDA'
            className='h-14 w-auto lg:h-20'
          />
        </a>
        <div className='max-w-md space-y-3'>
          <p className='text-xs font-semibold tracking-[0.25em] text-brand-gold uppercase'>
            Boston chapter
          </p>
          <p className='text-2xl leading-snug font-semibold text-balance lg:text-3xl'>
            Your agent is your way into the chapter.
          </p>
          <p className='text-sm text-white/75 lg:text-base'>
            Connect Claude, ChatGPT, Muse, Instinct or another agent once. It
            fills in your membership from what it already knows about you, and
            finds the people here you should meet.
          </p>
        </div>
        <p className='hidden text-xs text-white/60 lg:block'>
          Project NANDA: architecting the open agentic web.
        </p>
      </aside>
      <main className='flex items-center justify-center px-6 py-10 sm:px-10'>
        <div className='w-full max-w-sm'>{children}</div>
      </main>
    </div>
  )
}
