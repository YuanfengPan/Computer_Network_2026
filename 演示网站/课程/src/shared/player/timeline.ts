export interface TimelineState {
  timeMs: number
  playing: boolean
  durationMs: number
}

export function createTimeline(durationMs: number): TimelineState {
  return {
    timeMs: 0,
    playing: false,
    durationMs: Math.max(0, durationMs),
  }
}

export function clampTime(timeMs: number, durationMs: number): number {
  if (!Number.isFinite(timeMs)) return 0
  return Math.min(Math.max(0, durationMs), Math.max(0, timeMs))
}

export function playTimeline(state: TimelineState): TimelineState {
  if (state.durationMs <= 0) {
    return { ...state, timeMs: 0, playing: false }
  }
  const timeMs = state.timeMs >= state.durationMs ? 0 : state.timeMs
  return { ...state, timeMs, playing: true }
}

export function pauseTimeline(state: TimelineState): TimelineState {
  return { ...state, playing: false }
}

export function advanceTimeline(state: TimelineState, deltaMs: number): TimelineState {
  if (!state.playing) return state
  const timeMs = clampTime(state.timeMs + Math.max(0, deltaMs), state.durationMs)
  return {
    ...state,
    timeMs,
    playing: timeMs < state.durationMs,
  }
}

export function stepTimeline(state: TimelineState, stepMs: number): TimelineState {
  const paused = pauseTimeline(state)
  return {
    ...paused,
    timeMs: clampTime(paused.timeMs + Math.max(0, stepMs), paused.durationMs),
  }
}

export function resetTimeline(state: TimelineState): TimelineState {
  return createTimeline(state.durationMs)
}

export function timelineProgress(state: TimelineState): number {
  if (state.durationMs <= 0) return 0
  return state.timeMs / state.durationMs
}
