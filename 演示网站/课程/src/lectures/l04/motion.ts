export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function wrapSvgLabel(text: string, maxWidth: number, fontSize: number): string[] {
  const lines: string[] = []
  let line = ''
  let width = 0
  for (const ch of text) {
    const next = ch.charCodeAt(0) > 0xff ? fontSize : fontSize * 0.58
    if (line && width + next > maxWidth) {
      lines.push(line)
      line = ch
      width = next
    } else {
      line += ch
      width += next
    }
  }
  if (line) lines.push(line)
  return lines.length ? lines : ['']
}

export function flightPoint(
  timeMs: number,
  startMs: number,
  endMs: number,
  from: { x: number; y: number },
  to: { x: number; y: number },
): { x: number; y: number } | null {
  if (timeMs < startMs || timeMs >= endMs) return null
  const t = clamp01((timeMs - startMs) / Math.max(1, endMs - startMs))
  return {
    x: from.x + (to.x - from.x) * t,
    y: from.y + (to.y - from.y) * t,
  }
}
