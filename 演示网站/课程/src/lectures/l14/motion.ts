export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function segment(timeMs: number, startMs: number, endMs: number): number {
  if (endMs <= startMs) return timeMs >= endMs ? 1 : 0
  return clamp01((timeMs - startMs) / (endMs - startMs))
}

export function lerp(from: number, to: number, progress: number): number {
  return from + (to - from) * progress
}

export function eventsUpTo(
  timeMs: number,
  items: { at: number; id: string; text: string }[],
): { id: string; text: string }[] {
  return items.filter((item) => timeMs + 1e-6 >= item.at).map(({ id, text }) => ({ id, text }))
}
