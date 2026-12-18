import { Label } from '@/components/ui/label'

type FieldProps = {
  id: string
  label: string
  hint?: string
  error?: string
  children: React.ReactNode
}

/** A labelled form control with an optional hint and error line. */
export function Field({ id, label, hint, error, children }: FieldProps) {
  return (
    <div className='grid gap-1.5'>
      <Label htmlFor={id}>{label}</Label>
      {children}
      {hint && !error && (
        <p id={`${id}-hint`} className='text-xs text-muted-foreground'>
          {hint}
        </p>
      )}
      {error && (
        <p id={`${id}-error`} role='alert' className='text-sm text-destructive'>
          {error}
        </p>
      )}
    </div>
  )
}
