import { describe, expect, it } from 'vitest'
import { getDisplayNameInitials } from './utils'

describe('getDisplayNameInitials', () => {
  it('uses the first and last word', () => {
    expect(getDisplayNameInitials('Dana Maria Rivera')).toBe('DR')
  })

  it('uses two letters of a single word and ? for nothing', () => {
    expect(getDisplayNameInitials('chidi')).toBe('CH')
    expect(getDisplayNameInitials('   ')).toBe('?')
  })
})
