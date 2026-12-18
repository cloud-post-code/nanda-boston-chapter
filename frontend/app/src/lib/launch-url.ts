/**
 * Build the link that opens an agent with a prompt already typed in.
 * `template` is a provider's `launch_url`, e.g. "https://claude.ai/new?q={prompt}".
 * Returns null when the provider has no launch link.
 */
export function buildLaunchUrl(
  template: string | null,
  prompt: string
): string | null {
  if (!template) return null
  return template.split('{prompt}').join(encodeURIComponent(prompt))
}
