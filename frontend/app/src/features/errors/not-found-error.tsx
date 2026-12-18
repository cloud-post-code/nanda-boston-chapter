import { useRouter } from '@tanstack/react-router'
import { Button } from '@/components/ui/button'

export function NotFoundError() {
  const router = useRouter()
  return (
    <div className='flex h-svh w-full flex-col items-center justify-center gap-2 px-6 text-center'>
      <h1 className='text-2xl font-bold'>Page not found</h1>
      <p className='text-muted-foreground'>
        There is nothing at this address in the member dashboard.
      </p>
      <div className='mt-6 flex gap-3'>
        <Button variant='outline' onClick={() => router.history.back()}>
          Go back
        </Button>
        <Button onClick={() => void router.navigate({ to: '/hub' })}>
          Agent Hub
        </Button>
      </div>
    </div>
  )
}
