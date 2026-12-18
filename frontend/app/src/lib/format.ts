import { format, formatDistanceToNow, isSameDay } from 'date-fns'

function pad(value: number): string {
  return String(Math.trunc(Math.abs(value))).padStart(2, '0')
}

/** Local wall time with the browser's UTC offset: 2027-01-14T18:30:00-05:00 */
export function toIsoWithOffset(date: Date): string {
  const offset = -date.getTimezoneOffset()
  const sign = offset >= 0 ? '+' : '-'
  return (
    `${format(date, "yyyy-MM-dd'T'HH:mm:ss")}` +
    `${sign}${pad(offset / 60)}:${pad(offset % 60)}`
  )
}

/** "2027-01-14" + "18:30" in the browser's timezone. Null when incomplete. */
export function localDateTime(date: string, time: string): Date | null {
  if (!date || !time) return null
  const parsed = new Date(`${date}T${time}:00`)
  return Number.isNaN(parsed.getTime()) ? null : parsed
}

export function greetingFor(now: Date): string {
  const hour = now.getHours()
  if (hour >= 5 && hour < 12) return 'Good morning'
  if (hour >= 12 && hour < 18) return 'Good afternoon'
  return 'Good evening'
}

export function firstName(name: string): string {
  return name.trim().split(/\s+/)[0] || 'there'
}

export function relativeTime(iso: string | null): string {
  if (!iso) return 'never'
  return formatDistanceToNow(new Date(iso), { addSuffix: true })
}

export function formatDateTime(iso: string): string {
  return format(new Date(iso), 'EEE d MMM yyyy, h:mm a')
}

function formatTime(iso: string): string {
  return format(new Date(iso), 'h:mm a')
}

/** "Thu 14 Jan 2027, 6:00 PM – 8:00 PM", or both dates when they differ. */
export function formatEventWhen(startsAt: string, endsAt: string | null) {
  if (!endsAt) return formatDateTime(startsAt)
  const sameDay = isSameDay(new Date(startsAt), new Date(endsAt))
  const end = sameDay ? formatTime(endsAt) : formatDateTime(endsAt)
  return `${formatDateTime(startsAt)} – ${end}`
}

export function count(n: number, singular: string, plural = `${singular}s`) {
  return `${n} ${n === 1 ? singular : plural}`
}
