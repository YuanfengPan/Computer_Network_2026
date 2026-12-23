import { useCallback, useEffect, useMemo, useRef, useState } from 'react'

import { emptyFlags } from './helpers'
import type { Flight, InjectFlags, Scene, Simulator, StepResult } from './types'

export function useDemoPlayer(factory: () => Simulator, resetKey: string) {
  const simRef = useRef<Simulator>(factory())
  const flagsRef = useRef<InjectFlags>(emptyFlags())
  const stepRef = useRef<StepResult | null>(null)
  const rafRef = useRef<number>(0)
  const startRef = useRef<number>(0)
  const playingRef = useRef(false)

  const [scene, setScene] = useState<Scene>(() => simRef.current.scene())
  const [flights, setFlights] = useState<Flight[]>([])
  const [caption, setCaption] = useState('点击播放或单步，观察分组与确认如何在不可靠信道上传输。')
  const [log, setLog] = useState<string[]>([])
  const [playing, setPlaying] = useState(false)
  const [done, setDone] = useState(false)
  const [flags, setFlags] = useState<InjectFlags>(emptyFlags())
  const [busy, setBusy] = useState(false)

  const syncFlags = (next: InjectFlags) => {
    flagsRef.current = next
    setFlags({ ...next })
  }

  const applyProgress = useCallback((progress: number) => {
    const step = stepRef.current
    if (!step) return
    setFlights(
      step.flights.map((flight) => {
        const stagger = flight.stagger ?? 0
        const local = Math.max(0, Math.min(1, (progress - stagger) / Math.max(0.001, 1 - stagger)))
        return {
          ...flight,
          progress: flight.lost ? Math.min(local, 0.58) : local,
        }
      }),
    )
  }, [])

  const finishStep = useCallback(() => {
    const step = stepRef.current
    if (!step) return
    stepRef.current = null
    setFlights([])
    setScene(step.sceneAfter)
    setCaption(step.caption)
    setLog((prev) => [...prev, step.log])
    setBusy(false)
    const finished = simRef.current.done()
    setDone(finished)
    if (playingRef.current && !finished) {
      window.setTimeout(() => {
        if (playingRef.current) startNextRef.current()
      }, 280)
    } else if (finished) {
      playingRef.current = false
      setPlaying(false)
    }
  }, [])

  const startNextRef = useRef<() => void>(() => {})

  const startNext = useCallback(() => {
    if (stepRef.current || simRef.current.done()) {
      if (simRef.current.done()) {
        playingRef.current = false
        setPlaying(false)
        setDone(true)
      }
      return
    }
    const step = simRef.current.next(flagsRef.current)
    syncFlags({ ...flagsRef.current })
    if (!step) {
      playingRef.current = false
      setPlaying(false)
      setDone(true)
      return
    }
    stepRef.current = step
    setBusy(true)
    setCaption(step.caption)
    applyProgress(0)
    startRef.current = performance.now()
    const tick = (now: number) => {
      const current = stepRef.current
      if (!current) return
      const progress = Math.min(1, (now - startRef.current) / current.durationMs)
      applyProgress(progress)
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(tick)
      } else {
        finishStep()
      }
    }
    rafRef.current = requestAnimationFrame(tick)
  }, [applyProgress, finishStep])

  startNextRef.current = startNext

  const reset = useCallback(() => {
    cancelAnimationFrame(rafRef.current)
    playingRef.current = false
    stepRef.current = null
    simRef.current = factory()
    const cleared = emptyFlags()
    flagsRef.current = cleared
    setFlags(cleared)
    setPlaying(false)
    setBusy(false)
    setDone(false)
    setFlights([])
    setLog([])
    setScene(simRef.current.scene())
    setCaption('点击播放或单步，观察分组与确认如何在不可靠信道上传输。')
  }, [factory])

  useEffect(() => {
    reset()
    return () => cancelAnimationFrame(rafRef.current)
  }, [reset, resetKey])

  const play = () => {
    if (done) return
    playingRef.current = true
    setPlaying(true)
    if (!stepRef.current) startNext()
  }

  const pause = () => {
    playingRef.current = false
    setPlaying(false)
  }

  const stepOnce = () => {
    playingRef.current = false
    setPlaying(false)
    if (!stepRef.current) startNext()
  }

  const inject = (key: keyof InjectFlags) => {
    const next = { ...flagsRef.current, [key]: !flagsRef.current[key] }
    syncFlags(next)
  }

  return useMemo(
    () => ({
      scene,
      flights,
      caption,
      log,
      playing,
      done,
      busy,
      flags,
      play,
      pause,
      stepOnce,
      reset,
      inject,
    }),
    [scene, flights, caption, log, playing, done, busy, flags],
  )
}
