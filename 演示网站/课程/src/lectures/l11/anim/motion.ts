export function clamp01(value: number): number {
  return Math.min(1, Math.max(0, value))
}

export function lerp(from: number, to: number, t: number): number {
  return from + (to - from) * clamp01(t)
}

export interface PacketView {
  id: string
  label: string
  x: number
  y: number
  visible: boolean
  lost?: boolean
}

export function fly(
  id: string,
  label: string,
  timeMs: number,
  startMs: number,
  endMs: number,
  fromLeft: boolean,
  y: number,
  lostAt?: number,
): PacketView {
  if (timeMs < startMs || timeMs > endMs + (lostAt !== undefined ? 700 : 0)) {
    return { id, label, x: 0, y, visible: false }
  }
  if (lostAt !== undefined) {
    const lostMs = startMs + (endMs - startMs) * lostAt
    if (timeMs >= lostMs) {
      const x = lerp(fromLeft ? 180 : 500, fromLeft ? 500 : 180, lostAt)
      return { id, label: `${label} ×丢失`, x, y, visible: timeMs <= lostMs + 700, lost: true }
    }
  }
  if (timeMs > endMs) return { id, label, x: 0, y, visible: false }
  const t = (timeMs - startMs) / (endMs - startMs)
  const x = lerp(fromLeft ? 180 : 500, fromLeft ? 500 : 180, t)
  return { id, label, x, y, visible: true }
}
