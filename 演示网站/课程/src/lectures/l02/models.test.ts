import { describe, expect, it } from 'vitest'
import { checkAnswer } from '../../shared/checker'
import {
  DEFAULT_SWITCH_PARAMS,
  circuitTotalMs,
  packetTotalMs,
  switchingFrame,
  transDelayMs,
} from './delayModel'
import { encapFrame, encapStateId } from './encapModel'
import { lecture02Questions } from './questions'

function findTime(predicate: (timeMs: number) => boolean): number {
  for (let timeMs = 0; timeMs <= 12000; timeMs += 20) {
    if (predicate(timeMs)) return timeMs
  }
  return -1
}

describe('lecture 02 models', () => {
  it('matches the slide transmission delay example', () => {
    expect(transDelayMs(DEFAULT_SWITCH_PARAMS)).toBeCloseTo(0.1)
  })

  it('simulation clock and packet position change over time', () => {
    const early = switchingFrame(1000, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet' })
    const later = switchingFrame(4000, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet' })
    expect(later.simMs).toBeGreaterThan(early.simMs)
    expect(later.packetViews[0].x).not.toBe(early.packetViews[0].x)
  })

  it('exposes store-and-forward and drop states', () => {
    const storeAt = findTime((timeMs) => switchingFrame(timeMs, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet' }).stateId === 'sf-storing')
    expect(storeAt).toBeGreaterThan(0)
    const dropAt = findTime(
      (timeMs) => switchingFrame(timeMs, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet', congested: true }).stateId === 'sf-queue-drop',
    )
    expect(dropAt).toBeGreaterThan(0)
    const dropped = switchingFrame(dropAt, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet', congested: true })
    expect(dropped.packetViews.some((packet) => packet.dropped && packet.label.startsWith('P4'))).toBe(true)
  })

  it('side-by-side default run finishes circuit setup and bit flow', () => {
    const end = switchingFrame(12000, DEFAULT_SWITCH_PARAMS)
    expect(end.totalSimMs).toBeGreaterThanOrEqual(circuitTotalMs(DEFAULT_SWITCH_PARAMS))
    expect(end.circuitReady).toBe(true)
    expect(end.circuitBits.length).toBeGreaterThan(1)
    expect(end.circuitBits.every((bit) => bit.id !== 'setup')).toBe(true)
    expect(end.circuitBits.some((bit) => bit.label === '已到达')).toBe(true)
    expect(new Set(end.circuitBits.map((bit) => bit.y)).size).toBe(1)
    expect(end.caption).toContain('比特')
    const flowing = switchingFrame(9000, DEFAULT_SWITCH_PARAMS)
    const xs = flowing.circuitBits.map((bit) => bit.x)
    expect(new Set(xs).size).toBe(xs.length)
  })

  it('keeps in-flight and queued packets on separate rows', () => {
    const dropAt = findTime(
      (timeMs) => switchingFrame(timeMs, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet', congested: true }).stateId === 'sf-queue-drop',
    )
    const frame = switchingFrame(dropAt, { ...DEFAULT_SWITCH_PARAMS, mode: 'packet', congested: true })
    const flying = frame.packetViews.filter((packet) => !packet.dropped && !packet.stored)
    const ys = flying.map((packet) => packet.y)
    expect(new Set(ys).size).toBe(ys.length)
    expect(frame.packetViews.every((packet) => packet.y >= 186)).toBe(true)
  })

  it('higher rate shortens packet completion time', () => {
    const slow = packetTotalMs({ ...DEFAULT_SWITCH_PARAMS, rateMbps: 10 })
    const fast = packetTotalMs({ ...DEFAULT_SWITCH_PARAMS, rateMbps: 100 })
    expect(fast).toBeLessThan(slow)
  })

  it('encapsulation adds headers then lets the router open layer 3', () => {
    expect(encapStateId(4000, true)).toBe('encap-headers-added')
    expect(encapFrame(4000, true).headers).toEqual(['Hl', 'Hn', 'Ht'])
    expect(encapStateId(9000, true)).toBe('encap-router-open')
    expect(encapFrame(9000, true).headers).toEqual(['Hn', 'Ht'])
  })

  it('has 12 questions and grades the delay calculation', () => {
    expect(lecture02Questions).toHaveLength(12)
    const calc = lecture02Questions.find((question) => question.id === 'l02-q1')
    expect(calc?.kind).toBe('calc')
    if (calc?.kind === 'calc') {
      expect(checkAnswer(calc, { kind: 'calc', value: 0.1, unit: '毫秒' }).correct).toBe(true)
      expect(checkAnswer(calc, { kind: 'calc', value: 1, unit: '毫秒' }).correct).toBe(false)
    }
  })
})
