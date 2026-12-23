import { describe, expect, it } from 'vitest'
import { scoreView } from './scoreModel'
import { seqView } from './seqModel'

const RECV_WINDOW_TOP = 372

describe('lecture 21 models', () => {
  it('gives different scores to incomplete and complete term answers', () => {
    const view = scoreView(12000, 'term', 'complete')
    expect(view.stateId).toBe('l21-term-scored')
    expect(view.completeScore).toBe(3)
    expect(view.incompleteScore).toBe(0)
  })

  it('moves score chips as time advances', () => {
    const early = scoreView(2000, 'term', 'complete')
    const later = scoreView(2500, 'term', 'complete')
    expect(early.chips.length).toBeGreaterThan(0)
    expect(later.chips[0]?.x).not.toBe(early.chips[0]?.x)
  })

  it('keeps lost acknowledgements visible while the timer advances', () => {
    const waiting = seqView(6000, 'gbn', 3, 4)
    expect(waiting.stateId).toBe('l21-seq-waiting')
    expect(waiting.packets.some((packet) => packet.label.includes('×'))).toBe(true)
    const later = seqView(7000, 'gbn', 3, 4)
    expect(later.timerRatio).toBeGreaterThan(waiting.timerRatio)
  })

  it('marks the course example feasible for GBN and infeasible for SR', () => {
    expect(seqView(16000, 'gbn', 3, 4).stateId).toBe('l21-seq-gbn-ok')
    expect(seqView(16000, 'sr', 3, 4).stateId).toBe('l21-seq-sr-bad')
    expect(seqView(16000, 'sr', 3, 8).feasible).toBe(true)
  })

  it('slides the receive window after packets arrive', () => {
    const before = seqView(1000, 'sr', 3, 4)
    const after = seqView(4500, 'sr', 3, 4)
    expect(before.recvWindow).toEqual([0, 1, 2])
    expect(after.recvWindow).toEqual([3, 0, 1])
  })

  it('keeps lost acknowledgements and retransmissions visible on the timeout step', () => {
    const timeout = seqView(9100, 'gbn', 3, 4)
    expect(timeout.stateId).toBe('l21-seq-gbn-retx')
    expect(timeout.timerLabel).toContain('到期')
    expect(timeout.packets.some((packet) => packet.label.includes('ACK') && packet.label.includes('×'))).toBe(true)
    expect(timeout.packets.some((packet) => packet.label.startsWith('重传'))).toBe(true)
  })

  it('keeps ACK 4 above the receive window when the window is 5', () => {
    const waiting = seqView(6200, 'gbn', 5, 8)
    const ack = waiting.packets.find((packet) => packet.label.includes('ACK 4'))
    expect(ack).toBeTruthy()
    expect((ack?.y ?? 0) + 13).toBeLessThan(RECV_WINDOW_TOP)
  })

  it('keeps the proof score chips above the canvas caption', () => {
    const view = scoreView(11000, 'proof', 'complete')
    expect(view.chips).toHaveLength(4)
    const last = view.chips[view.chips.length - 1]
    expect((last?.y ?? 0) + 368 + 26).toBeLessThan(512)
  })
})
