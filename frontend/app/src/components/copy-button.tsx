import { Check, Copy } from 'lucide-react'
import { useCopy } from '@/hooks/use-copy'
import { Button } from '@/components/ui/button'

type CopyButtonProps = Omit<React.ComponentProps<typeof Button>, 'onClick'> & {
  text: string
  label?: string
}

export function CopyButton({
  text,
  label = 'Copy',
  variant = 'outline',
  size = 'sm',
  ...props
}: CopyButtonProps) {
  const { copied, copy } = useCopy()
  return (
    <Button
      type='button'
      variant={variant}
      size={size}
      onClick={() => void copy(text)}
      {...props}
    >
      {copied ? <Check aria-hidden='true' /> : <Copy aria-hidden='true' />}
      <span aria-live='polite'>{copied ? 'Copied' : label}</span>
    </Button>
  )
}
