import { useEffect, useState } from 'react'
import { toast } from 'sonner'

/** Copy text to the clipboard and report "copied" for a moment. */
export function useCopy() {
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!copied) return
    const timer = window.setTimeout(() => setCopied(false), 2000)
    return () => window.clearTimeout(timer)
  }, [copied])

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
    } catch {
      toast.error('Could not copy. Select the text and copy it by hand.')
    }
  }

  return { copied, copy }
}
