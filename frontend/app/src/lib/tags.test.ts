import { describe, expect, it } from 'vitest'
import { mergeTags, parseTags } from './tags'

describe('parseTags', () => {
  it('splits on commas and new lines and trims', () => {
    expect(parseTags(' event hosting, intros\nMCP ,, ')).toEqual([
      'event hosting',
      'intros',
      'MCP',
    ])
  })

  it('returns nothing for blank text', () => {
    expect(parseTags('  ,  ')).toEqual([])
  })
})

describe('mergeTags', () => {
  it('appends new tags and skips duplicates whatever their case', () => {
    expect(mergeTags(['MCP'], ['mcp', 'A2A', 'a2a'])).toEqual(['MCP', 'A2A'])
  })
})
