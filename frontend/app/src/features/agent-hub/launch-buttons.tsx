import { ExternalLink } from 'lucide-react'
import { buildLaunchUrl } from '@/lib/launch-url'
import { type Provider, type ProviderId } from '@/lib/types'
import { Button } from '@/components/ui/button'
import { CopyButton } from '@/components/copy-button'

const LAUNCH_ORDER: ProviderId[] = ['claude', 'chatgpt', 'muse', 'instinct']

type LaunchLinkProps = {
  href: string
  label: string
  variant?: 'default' | 'outline'
}

/** Opens an agent in a new tab with the prompt already typed in. */
export function LaunchLink({ href, label, variant }: LaunchLinkProps) {
  return (
    <Button asChild size='sm' variant={variant ?? 'outline'}>
      <a href={href} target='_blank' rel='noopener'>
        {label}
        <ExternalLink aria-hidden='true' />
      </a>
    </Button>
  )
}

type Props = {
  prompt: string
  providers: Provider[]
}

/** "Open in Claude", "Open in ChatGPT", ... and "Copy prompt". */
export function PromptLaunchButtons({ prompt, providers }: Props) {
  const links = LAUNCH_ORDER.flatMap((id) => {
    const provider = providers.find((candidate) => candidate.id === id)
    const href = provider ? buildLaunchUrl(provider.launch_url, prompt) : null
    return provider && href ? [{ id, name: provider.name, href }] : []
  })
  return (
    <div className='flex flex-wrap gap-2'>
      {links.map((link, index) => (
        <LaunchLink
          key={link.id}
          href={link.href}
          label={`Open in ${link.name}`}
          variant={index === 0 ? 'default' : 'outline'}
        />
      ))}
      <CopyButton text={prompt} label='Copy prompt' />
    </div>
  )
}
