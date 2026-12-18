import { useState } from 'react'
import { X } from 'lucide-react'
import { mergeTags, parseTags } from '@/lib/tags'
import { Badge } from '@/components/ui/badge'

type TagInputProps = {
  id: string
  value: string[]
  onChange: (value: string[]) => void
  placeholder?: string
  'aria-describedby'?: string
}

/**
 * A list of short phrases. Enter or a comma adds one; Backspace removes the
 * last. Tags sit inside the field so adding one does not move the page.
 */
export function TagInput({ id, value, onChange, ...props }: TagInputProps) {
  const [draft, setDraft] = useState('')

  function commit(text: string) {
    setDraft('')
    const added = parseTags(text)
    if (added.length > 0) onChange(mergeTags(value, added))
  }

  function onKeyDown(event: React.KeyboardEvent<HTMLInputElement>) {
    if (event.key === 'Enter') {
      event.preventDefault()
      commit(draft)
    } else if (event.key === 'Backspace' && !draft && value.length > 0) {
      onChange(value.slice(0, -1))
    }
  }

  return (
    <div className='flex min-h-9 flex-wrap items-center gap-1.5 rounded-md border border-input bg-transparent px-2 py-1 shadow-xs focus-within:border-ring focus-within:ring-[3px] focus-within:ring-ring/50 dark:bg-input/30'>
      {value.map((tag) => (
        <Badge key={tag} variant='secondary' className='gap-1 text-sm'>
          {tag}
          <button
            type='button'
            aria-label={`Remove ${tag}`}
            className='rounded-sm outline-none hover:text-destructive focus-visible:ring-2 focus-visible:ring-ring'
            onClick={() => onChange(value.filter((v) => v !== tag))}
          >
            <X className='size-3' aria-hidden='true' />
          </button>
        </Badge>
      ))}
      <input
        id={id}
        value={draft}
        className='min-w-28 flex-1 bg-transparent py-0.5 text-base outline-none placeholder:text-muted-foreground md:text-sm'
        onChange={(event) => {
          const text = event.target.value
          // A typed or pasted comma finishes the tags before it.
          if (/[,\n]/.test(text)) commit(text)
          else setDraft(text)
        }}
        onKeyDown={onKeyDown}
        onBlur={() => commit(draft)}
        {...props}
      />
    </div>
  )
}
