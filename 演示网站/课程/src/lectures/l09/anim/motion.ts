export function clamp01(value: number): number {
  if (!Number.isFinite(value)) return 0
  return Math.min(1, Math.max(0, value))
}

export function lerp(from: number, to: number, t: number): number {
  return from + (to - from) * clamp01(t)
}

export function progressBetween(timeMs: number, startMs: number, endMs: number): number {
  if (endMs <= startMs) return timeMs >= endMs ? 1 : 0
  return clamp01((timeMs - startMs) / (endMs - startMs))
}

export interface FlightSpec {
  id: string
  label: string
  startMs: number
  endMs: number
  fromLeft: boolean
  lane: number
  lostAt?: number
}

export interface FlightView {
  id: string
  label: string
  x: number
  y: number
  lost: boolean
  visible: boolean
}

const LEFT_X = 188
const RIGHT_X = 500

export function flightView(spec: FlightSpec, timeMs: number, baseY = 78): FlightView {
  const y = baseY + spec.lane * 36
  if (timeMs < spec.startMs) {
    return { id: spec.id, label: spec.label, x: spec.fromLeft ? LEFT_X : RIGHT_X, y, lost: false, visible: false }
  }
  const lostMoment = spec.lostAt === undefined ? undefined : spec.startMs + (spec.endMs - spec.startMs) * spec.lostAt
  if (lostMoment !== undefined && timeMs >= lostMoment) {
    const x = lerp(spec.fromLeft ? LEFT_X : RIGHT_X, spec.fromLeft ? RIGHT_X : LEFT_X, spec.lostAt ?? 0.5)
    return { id: spec.id, label: `${spec.label} ×丢失`, x, y, lost: true, visible: timeMs <= lostMoment + 900 }
  }
  if (timeMs >= spec.endMs) {
    return { id: spec.id, label: spec.label, x: spec.fromLeft ? RIGHT_X : LEFT_X, y, lost: false, visible: false }
  }
  const t = progressBetween(timeMs, spec.startMs, spec.endMs)
  const x = lerp(spec.fromLeft ? LEFT_X : RIGHT_X, spec.fromLeft ? RIGHT_X : LEFT_X, t)
  return { id: spec.id, label: spec.label, x, y, lost: false, visible: true }
}

export function eventsUntil<T extends { atMs: number }>(events: T[], timeMs: number): T[] {
  return events.filter((event) => event.atMs <= timeMs + 1e-6)
}
