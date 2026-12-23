import { describe, expect, it } from 'vitest'
import { compareScene } from './anim/compareScene'

describe('lecture 10 comparison curves', () => {
  it('starts Reno, CUBIC, and BBR from a comparable window and grows only through now', () => {
    const params = { bandwidthMbps: 40, rttMs: 80 }
    const start = compareScene(params, 0)
    expect(start.reno).toBeCloseTo(1, 5)
    expect(start.cubic).toBeCloseTo(1, 5)
    expect(start.bbr).toBeCloseTo(1, 5)
    expect(start.points.every((point) => point.t <= 0)).toBe(true)

    const later = compareScene(params, 4000)
    expect(later.points.every((point) => point.t <= 4000)).toBe(true)
    expect(later.cubic).toBeGreaterThan(start.cubic)
    expect(later.reno).toBeGreaterThan(start.reno)
    expect(later.bbr).toBeGreaterThan(start.bbr)

    const wide = compareScene({ bandwidthMbps: 93, rttMs: 80 }, 0)
    expect(wide.cubic).toBeCloseTo(1, 5)
    expect(wide.bdp).toBeGreaterThan(start.bdp)

    const end = compareScene(params, 8200)
    expect(end.bbrQueue).toBeLessThan(end.renoQueue)
    expect(end.stateId).toBe('l10-compare-late')
  })
})
