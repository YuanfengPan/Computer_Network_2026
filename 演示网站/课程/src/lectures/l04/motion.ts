export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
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
