import { useRouter } from '@tanstack/react-router'
import { Button } from '@/components/ui/button'

export function GeneralError() {
  const router = useRouter()
  return (
    <div className='flex h-svh w-full flex-col items-center justify-center gap-2 px-6 text-center'>
      <h1 className='text-2xl font-bold'>Something went wrong</h1>
      <p className='text-muted-foreground'>
        The page could not be shown. Try again, or go back to the Agent Hub.
      </p>
      <div className='mt-6 flex gap-3'>
        <Button variant='outline' onClick={() => void router.invalidate()}>
          Try again
        </Button>
        <Button onClick={() => void router.navigate({ to: '/hub' })}>
          Agent Hub
        </Button>
      </div>
    </div>
  )
}
