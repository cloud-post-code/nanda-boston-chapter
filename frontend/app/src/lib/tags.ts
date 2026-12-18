/** Split typed or pasted text into tags: commas and new lines separate them. */
export function parseTags(text: string): string[] {
  return text
    .split(/[,\n]/)
    .map((part) => part.trim())
    .filter(Boolean)
}

/** Add tags to a list, skipping ones already there (case-insensitive). */
export function mergeTags(current: string[], added: string[]): string[] {
  const seen = new Set(current.map((tag) => tag.toLowerCase()))
  const merged = [...current]
  for (const tag of added) {
    if (seen.has(tag.toLowerCase())) continue
    seen.add(tag.toLowerCase())
    merged.push(tag)
  }
  return merged
}
