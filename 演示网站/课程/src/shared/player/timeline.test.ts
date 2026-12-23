import { describe, expect, it } from 'vitest'
import {
  advanceTimeline,
  createTimeline,
  pauseTimeline,
  playTimeline,
  resetTimeline,
  stepTimeline,
} from './timeline'

describe('timeline player clock', () => {
  it('pause freezes the current moment', () => {
    let state = playTimeline(createTimeline(2000))
    state = advanceTimeline(state, 640)
    expect(state.timeMs).toBe(640)
    state = pauseTimeline(state)
    const frozen = advanceTimeline(state, 900)
    expect(frozen.playing).toBe(false)
    expect(frozen.timeMs).toBe(640)
  })

  it('step advances one slice and stays paused, including mid-flight', () => {
    let state = playTimeline(createTimeline(2000))
    state = advanceTimeline(state, 350)
    state = stepTimeline(state, 200)
    expect(state.playing).toBe(false)
    expect(state.timeMs).toBe(550)
  })

  it('reset returns to the initial frozen moment', () => {
    let state = playTimeline(createTimeline(2000))
    state = advanceTimeline(state, 800)
    state = resetTimeline(state)
    expect(state).toEqual(createTimeline(2000))
  })
})
