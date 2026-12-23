import { act, renderHook } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useTimelinePlayer } from './useTimelinePlayer'

describe('useTimelinePlayer', () => {
  let now = 0
  let frames: FrameRequestCallback[] = []

  beforeEach(() => {
    now = 0
    frames = []
    vi.stubGlobal('requestAnimationFrame', (cb: FrameRequestCallback) => {
      frames.push(cb)
      return frames.length
    })
    vi.stubGlobal('cancelAnimationFrame', () => {
      frames = []
    })
    vi.spyOn(performance, 'now').mockImplementation(() => now)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  function flush(ms: number) {
    now += ms
    const pending = frames
    frames = []
    pending.forEach((cb) => cb(now))
  }

  it('pause freezes time even if later frames would have run', () => {
    const { result } = renderHook(() => useTimelinePlayer(2000, 200))

    act(() => {
      result.current.play()
    })
    act(() => {
      flush(0)
      flush(400)
    })
    expect(result.current.timeMs).toBe(400)

    act(() => {
      result.current.pause()
    })
    const frozen = result.current.timeMs
    act(() => {
      flush(800)
    })
    expect(result.current.playing).toBe(false)
    expect(result.current.timeMs).toBe(frozen)
    expect(result.current.timeMs).toBe(400)
  })

  it('step pauses and can stop between whole seconds', () => {
    const { result } = renderHook(() => useTimelinePlayer(2000, 200))
    act(() => {
      result.current.play()
    })
    act(() => {
      flush(0)
      flush(350)
    })
    act(() => {
      result.current.step()
    })
    expect(result.current.playing).toBe(false)
    expect(result.current.timeMs).toBe(550)
  })

  it('reset returns to time zero', () => {
    const { result } = renderHook(() => useTimelinePlayer(2000, 200))
    act(() => {
      result.current.step()
      result.current.step()
    })
    expect(result.current.timeMs).toBe(400)
    act(() => {
      result.current.reset()
    })
    expect(result.current.timeMs).toBe(0)
    expect(result.current.playing).toBe(false)
  })
})
