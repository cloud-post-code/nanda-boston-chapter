import { describe, expect, it } from 'vitest'
import { firstName, greetingFor, toIsoWithOffset } from './format'

describe('toIsoWithOffset', () => {
  it('keeps the local wall time and appends the offset', () => {
    const date = new Date(2027, 0, 14, 18, 30, 0)
    const iso = toIsoWithOffset(date)
    expect(iso).toMatch(/^2027-01-14T18:30:00[+-]\d{2}:\d{2}$/)
    expect(new Date(iso).getTime()).toBe(date.getTime())
  })
})

describe('greetingFor', () => {
  it('picks morning, afternoon and evening by hour', () => {
    expect(greetingFor(new Date(2027, 0, 1, 8))).toBe('Good morning')
    expect(greetingFor(new Date(2027, 0, 1, 12))).toBe('Good afternoon')
    expect(greetingFor(new Date(2027, 0, 1, 19))).toBe('Good evening')
    expect(greetingFor(new Date(2027, 0, 1, 2))).toBe('Good evening')
  })
})

describe('firstName', () => {
  it('returns the first word of a name', () => {
    expect(firstName('  Dana Rivera ')).toBe('Dana')
    expect(firstName('')).toBe('there')
  })
})
