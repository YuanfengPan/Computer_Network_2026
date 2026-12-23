import { describe, expect, it } from 'vitest'
import { scoreView } from './scoreModel'
import { seqView } from './seqModel'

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
})
