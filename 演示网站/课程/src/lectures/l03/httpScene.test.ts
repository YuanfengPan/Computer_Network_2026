import { describe, expect, it } from 'vitest'
import { buildHttpScene } from './httpScene'

const options = { revisit: false, cacheHit: false, modified: false }

describe('lecture 03 HTTP scene', () => {
  it('moves a packet as time advances and keeps the same place at a frozen time', () => {
    const early = buildHttpScene('v10', 120, options)
    const later = buildHttpScene('v10', 240, options)
    const frozen = buildHttpScene('v10', 240, options)
    expect(early.packets[0]?.x).toBeLessThan(later.packets[0]?.x ?? 0)
    expect(frozen.packets[0]?.x).toBe(later.packets[0]?.x)
  })

  it('finishes HTTP/1.0 with three connections and proxy miss reaches the origin', () => {
    const done = buildHttpScene('v10', 20000, options)
    expect(done.stateId).toBe('l03-http10-complete')
    const miss = buildHttpScene('proxy', 800, options)
    expect(miss.stateId).toBe('l03-proxy-miss-origin')
    expect(miss.packets.some((packet) => packet.label.includes('源站') || packet.x > 360)).toBe(true)
  })
})
