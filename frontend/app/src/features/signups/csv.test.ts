import { describe, expect, it } from 'vitest'
import { toCsv } from './csv'

describe('toCsv', () => {
  it('writes a header and one quoted row per person', () => {
    const csv = toCsv([
      {
        name: 'Ada "The Countess" Lovelace',
        email: 'ada@example.com',
        source: '',
        joined_at: '2027-01-07T23:00:00Z',
      },
    ])
    expect(csv).toBe(
      'name,email,joined_at\n"Ada ""The Countess"" Lovelace","ada@example.com","2027-01-07T23:00:00Z"'
    )
  })

  it('stops a name from running as a spreadsheet formula', () => {
    const csv = toCsv([
      { name: '=HYPERLINK("x")', email: 'a@b.co', source: '', joined_at: '' },
    ])
    expect(csv.split('\n')[1].startsWith(`"'=HYPERLINK`)).toBe(true)
  })
})
