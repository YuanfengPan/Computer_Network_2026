import { useCallback, useEffect, useRef, useState } from 'react'
import {
  advanceTimeline,
  createTimeline,
  pauseTimeline,
  playTimeline,
  resetTimeline,
  stepTimeline,
  timelineProgress,
  type TimelineState,
} from './timeline'

export function useTimelinePlayer(durationMs: number, stepMs = 200) {
  const [state, setState] = useState<TimelineState>(() => createTimeline(durationMs))
  const stateRef = useRef(state)
  const rafRef = useRef(0)
  const lastStampRef = useRef<number | null>(null)
  const tickRef = useRef<(stamp: number) => void>(() => {})

  const stopClock = useCallback(() => {
    if (rafRef.current) {
      cancelAnimationFrame(rafRef.current)
      rafRef.current = 0
    }
  }, [])

  const commit = useCallback((next: TimelineState) => {
    stateRef.current = next
    setState(next)
  }, [])

  useEffect(() => {
    tickRef.current = (stamp: number) => {
      const current = stateRef.current
      if (!current.playing) {
        rafRef.current = 0
        return
      }
      const delta = lastStampRef.current === null ? 0 : stamp - lastStampRef.current
      lastStampRef.current = stamp
      const next = advanceTimeline(current, delta)
      commit(next)
      if (next.playing) {
        rafRef.current = requestAnimationFrame((nextStamp) => tickRef.current(nextStamp))
      } else {
        rafRef.current = 0
      }
    }
  }, [commit])

  const pause = useCallback(() => {
    stopClock()
    lastStampRef.current = null
    commit(pauseTimeline(stateRef.current))
  }, [commit, stopClock])

  const play = useCallback(() => {
    stopClock()
    const next = playTimeline(stateRef.current)
    commit(next)
    if (!next.playing) return
    lastStampRef.current = null
    rafRef.current = requestAnimationFrame((stamp) => tickRef.current(stamp))
  }, [commit, stopClock])

  const step = useCallback(() => {
    stopClock()
    lastStampRef.current = null
    commit(stepTimeline(stateRef.current, stepMs))
  }, [commit, stepMs, stopClock])

  const reset = useCallback(() => {
    stopClock()
    lastStampRef.current = null
    commit(resetTimeline({ ...stateRef.current, durationMs }))
  }, [commit, durationMs, stopClock])

  useEffect(() => () => stopClock(), [stopClock])

  return {
    timeMs: state.timeMs,
    durationMs: state.durationMs,
    playing: state.playing,
    frozen: !state.playing,
    progress: timelineProgress(state),
    canStep: state.timeMs < state.durationMs,
    play,
    pause,
    step,
    reset,
  }
}
