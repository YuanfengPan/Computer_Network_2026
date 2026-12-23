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
