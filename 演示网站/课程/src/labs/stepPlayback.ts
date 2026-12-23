export function eventsThrough(
  items: { id: string; text: string }[],
  stepIndex: number,
): { id: string; text: string }[] {
  return items.slice(0, Math.max(0, stepIndex) + 1)
}

export function stepBlend(timeMs: number, intervalMs: number, lastIndex: number) {
  const raw = intervalMs <= 0 ? 0 : timeMs / intervalMs
  const from = Math.min(lastIndex, Math.max(0, Math.floor(raw + 1e-6)))
  const frac = from >= lastIndex ? 1 : Math.min(1, Math.max(0, raw - from))
  return { from, frac }
}
