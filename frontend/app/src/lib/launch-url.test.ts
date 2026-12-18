import { describe, expect, it } from 'vitest'
import { buildLaunchUrl } from './launch-url'

describe('buildLaunchUrl', () => {
  it('returns null when the provider has no launch URL', () => {
    expect(buildLaunchUrl(null, 'hello')).toBeNull()
  })

  it('replaces {prompt} with the URL-encoded prompt', () => {
    expect(
      buildLaunchUrl(
        'https://claude.ai/new?q={prompt}',
        'Find people & say "hi"?'
      )
    ).toBe('https://claude.ai/new?q=Find%20people%20%26%20say%20%22hi%22%3F')
  })

  it('encodes characters that would break a query string', () => {
    const url = buildLaunchUrl(
      'https://chatgpt.com/?q={prompt}',
      'a=b&c#d\nnext $& line'
    )
    expect(url).toBe(
      'https://chatgpt.com/?q=a%3Db%26c%23d%0Anext%20%24%26%20line'
    )
  })

  it('replaces every placeholder', () => {
    expect(buildLaunchUrl('x://{prompt}/{prompt}', 'a b')).toBe(
      'x://a%20b/a%20b'
    )
  })

  it('leaves a template without a placeholder unchanged', () => {
    expect(buildLaunchUrl('https://example.org/app', 'hello')).toBe(
      'https://example.org/app'
    )
  })
})
