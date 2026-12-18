import { describe, expect, it } from 'vitest'
import { render } from 'vitest-browser-react'
import { type Provider } from '@/lib/types'
import { PromptLaunchButtons } from './launch-buttons'

function provider(
  id: Provider['id'],
  name: string,
  launchUrl: string | null
): Provider {
  return { id, name, launch_url: launchUrl, connect: 'prompt', steps: [] }
}

const PROMPT = 'Check my inbox & tell me'

describe('PromptLaunchButtons', () => {
  it('links to Claude and ChatGPT with the encoded prompt, in a new tab', async () => {
    const screen = await render(
      <PromptLaunchButtons
        prompt={PROMPT}
        providers={[
          provider('claude', 'Claude', 'https://claude.ai/new?q={prompt}'),
          provider('chatgpt', 'ChatGPT', 'https://chatgpt.com/?q={prompt}'),
          provider('muse', 'Muse', null),
          provider('instinct', 'Instinct', null),
          provider('other', 'Another agent', null),
        ]}
      />
    )

    const claude = screen.getByRole('link', { name: 'Open in Claude' })
    await expect
      .element(claude)
      .toHaveAttribute(
        'href',
        'https://claude.ai/new?q=Check%20my%20inbox%20%26%20tell%20me'
      )
    await expect.element(claude).toHaveAttribute('target', '_blank')
    await expect.element(claude).toHaveAttribute('rel', 'noopener')
    await expect
      .element(screen.getByRole('link', { name: 'Open in ChatGPT' }))
      .toHaveAttribute(
        'href',
        'https://chatgpt.com/?q=Check%20my%20inbox%20%26%20tell%20me'
      )
    await expect
      .element(screen.getByRole('button', { name: 'Copy prompt' }))
      .toBeInTheDocument()
    expect(screen.getByRole('link').elements()).toHaveLength(2)
  })

  it('offers Muse and Instinct only when they have a launch URL', async () => {
    const screen = await render(
      <PromptLaunchButtons
        prompt={PROMPT}
        providers={[
          provider('muse', 'Muse', 'https://muse.example/new?p={prompt}'),
          provider('instinct', 'Instinct', null),
          provider('other', 'Another agent', 'https://other.example/{prompt}'),
        ]}
      />
    )

    await expect
      .element(screen.getByRole('link', { name: 'Open in Muse' }))
      .toBeInTheDocument()
    expect(screen.getByRole('link').elements()).toHaveLength(1)
  })
})
