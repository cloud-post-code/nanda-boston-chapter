import { z } from 'zod'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link } from '@tanstack/react-router'
import { Loader2 } from 'lucide-react'
import { useSignIn } from '@/hooks/use-session'
import { Button } from '@/components/ui/button'
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form'
import { Input } from '@/components/ui/input'
import { AuthLayout } from './auth-layout'

const schema = z.object({
  email: z.email('Enter your email address.'),
  password: z.string().min(1, 'Enter your password.'),
})

type Values = z.infer<typeof schema>

export function SignIn() {
  const signIn = useSignIn()
  const form = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { email: '', password: '' },
  })

  return (
    <AuthLayout>
      <h1 className='text-2xl font-bold tracking-tight'>Sign in</h1>
      <p className='mt-1 mb-6 text-sm text-muted-foreground'>
        Members of the Project NANDA Boston chapter.
      </p>
      <Form {...form}>
        <form
          noValidate
          className='grid gap-4'
          onSubmit={form.handleSubmit((values) => signIn.mutate(values))}
        >
          <FormField
            control={form.control}
            name='email'
            render={({ field }) => (
              <FormItem>
                <FormLabel>Email</FormLabel>
                <FormControl>
                  <Input type='email' autoComplete='email' {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name='password'
            render={({ field }) => (
              <FormItem>
                <FormLabel>Password</FormLabel>
                <FormControl>
                  <Input
                    type='password'
                    autoComplete='current-password'
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          {signIn.error && (
            <p role='alert' className='text-sm text-destructive'>
              {signIn.error.message}
            </p>
          )}
          <Button type='submit' disabled={signIn.isPending}>
            {signIn.isPending && (
              <Loader2 className='animate-spin' aria-hidden='true' />
            )}
            Sign in
          </Button>
        </form>
      </Form>
      <p className='mt-6 text-sm text-muted-foreground'>
        Not a member yet?{' '}
        <Link
          to='/sign-up'
          className='font-medium text-foreground underline underline-offset-4'
        >
          Join the chapter
        </Link>
      </p>
    </AuthLayout>
  )
}
