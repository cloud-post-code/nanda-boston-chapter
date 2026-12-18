import { z } from 'zod'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link, useLocation } from '@tanstack/react-router'
import { Loader2 } from 'lucide-react'
import { useSignUp } from '@/hooks/use-session'
import { Button } from '@/components/ui/button'
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form'
import { Input } from '@/components/ui/input'
import { AuthLayout } from './auth-layout'

const schema = z.object({
  name: z.string().trim().min(1, 'Enter your name.'),
  email: z.email('Enter your email address.'),
  password: z.string().min(8, 'Use at least 8 characters.'),
})

type Values = z.infer<typeof schema>

/** The invite code from a personal join link: /sign-up?invite=<code> */
function useInviteCode(): string | undefined {
  const search = useLocation({ select: (location) => location.searchStr })
  return new URLSearchParams(search).get('invite') ?? undefined
}

export function SignUp() {
  const inviteCode = useInviteCode()
  const signUp = useSignUp()
  const form = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { name: '', email: '', password: '' },
  })

  return (
    <AuthLayout>
      <h1 className='text-2xl font-bold tracking-tight'>Join the chapter</h1>
      <p className='mt-1 mb-6 text-sm text-muted-foreground'>
        {inviteCode
          ? 'You were invited by a member. Create your account, then connect your agent.'
          : 'Create your account, then connect your agent. It fills in the rest.'}
      </p>
      <Form {...form}>
        <form
          noValidate
          className='grid gap-4'
          onSubmit={form.handleSubmit((values) =>
            signUp.mutate({ ...values, invite_code: inviteCode })
          )}
        >
          <FormField
            control={form.control}
            name='name'
            render={({ field }) => (
              <FormItem>
                <FormLabel>Name</FormLabel>
                <FormControl>
                  <Input autoComplete='name' {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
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
                    autoComplete='new-password'
                    {...field}
                  />
                </FormControl>
                <FormDescription>At least 8 characters.</FormDescription>
                <FormMessage />
              </FormItem>
            )}
          />
          {signUp.error && (
            <p role='alert' className='text-sm text-destructive'>
              {signUp.error.message}
            </p>
          )}
          <Button type='submit' disabled={signUp.isPending}>
            {signUp.isPending && (
              <Loader2 className='animate-spin' aria-hidden='true' />
            )}
            Create account
          </Button>
        </form>
      </Form>
      <p className='mt-6 text-sm text-muted-foreground'>
        Already a member?{' '}
        <Link
          to='/sign-in'
          className='font-medium text-foreground underline underline-offset-4'
        >
          Sign in
        </Link>
      </p>
    </AuthLayout>
  )
}
