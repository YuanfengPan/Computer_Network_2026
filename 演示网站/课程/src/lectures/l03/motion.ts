export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * clamp01(t)
}

export function inFlight(timeMs: number, startMs: number, endMs: number): boolean {
  return timeMs >= startMs && timeMs < endMs
}

export function flightX(
  timeMs: number,
  startMs: number,
  endMs: number,
  fromX: number,
  toX: number,
): number | null {
  if (!inFlight(timeMs, startMs, endMs)) return null
  const span = Math.max(1, endMs - startMs)
  return lerp(fromX, toX, (timeMs - startMs) / span)
}

export function arrived(timeMs: number, atMs: number): boolean {
  return timeMs >= atMs
}

export function estimateLabelWidth(text: string, fontSize: number): number {
  let width = 0
  for (const ch of text) width += ch.charCodeAt(0) > 0xff ? fontSize : fontSize * 0.58
  return width
}

export function wrapSvgLabel(text: string, maxWidth: number, fontSize: number): string[] {
  const tokens = text.match(/[A-Za-z0-9./:_=-]+|./gs) ?? []
  const lines: string[] = []
  let line = ''
  let width = 0
  for (const token of tokens) {
    const next = estimateLabelWidth(token, fontSize)
    if (line && width + next > maxWidth) {
      lines.push(line.trimEnd())
      line = token.trimStart()
      width = estimateLabelWidth(line, fontSize)
    } else {
      line += token
      width += next
    }
  }
  if (line) lines.push(line.trimEnd())
  return lines.length ? lines : ['']
}
