import { type JoinRequest } from '@/lib/types'

/** Quote a cell, and neutralise values a spreadsheet would run as a formula. */
function cell(value: string): string {
  const safe = /^[=+\-@\t\r]/.test(value) ? `'${value}` : value
  return `"${safe.replace(/"/g, '""')}"`
}

export function toCsv(requests: JoinRequest[]): string {
  const rows = requests.map((r) =>
    [r.name, r.email, r.joined_at].map(cell).join(',')
  )
  return ['name,email,joined_at', ...rows].join('\n')
}
