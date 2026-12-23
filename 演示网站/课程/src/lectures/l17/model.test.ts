import { describe, expect, it } from 'vitest'
import {
  CRC_D,
  CRC_FRAME,
  CRC_G,
  CRC_R,
  STUFF_PAYLOAD,
  backoffChoices,
  crcDivide,
  crcRemainder,
  destuffBits,
  pureAlohaFrames,
  slottedAlohaFrames,
  stuffBits,
} from './model'

describe('lecture 17 model', () => {
  it('matches the slide CRC example', () => {
    const result = crcDivide(CRC_D, CRC_G)
    expect(result.remainder).toBe(CRC_R)
    expect(CRC_D + result.remainder).toBe(CRC_FRAME)
    expect(crcRemainder(CRC_FRAME, CRC_G)).toBe('00000')
    expect(result.steps.some((step) => step.xored)).toBe(true)
  })

  it('stuffs after five ones and destuffs back', () => {
    const stuffed = stuffBits(STUFF_PAYLOAD)
    expect(stuffed.output).toBe('011111001111100')
    expect(stuffed.events.some((event) => event.stuffed)).toBe(true)
    expect(destuffBits(stuffed.output).payload).toBe(STUFF_PAYLOAD)
  })

  it('marks overlapping pure ALOHA frames as collided', () => {
    const frames = pureAlohaFrames(true, 0.35)
    expect(frames).toHaveLength(2)
    expect(frames.every((frame) => frame.collided)).toBe(true)
    expect(pureAlohaFrames(false, 0.35)).toHaveLength(1)
  })

  it('only collides slotted ALOHA when both choose the same slot', () => {
    expect(slottedAlohaFrames(true).every((frame) => frame.collided)).toBe(true)
    expect(slottedAlohaFrames(false).every((frame) => frame.collided)).toBe(false)
  })

  it('lists binary exponential backoff choices', () => {
    expect(backoffChoices(1)).toEqual([0, 1])
    expect(backoffChoices(3)).toEqual([0, 1, 2, 3, 4, 5, 6, 7])
  })
})
