import { describe, expect, it } from 'vitest'
import { buildBtScene, buildChordScene, buildDistScene, buildVodScene, distributionTimes, successor } from './p2pScene'

describe('lecture 05 scenes', () => {
  it('changes distribution bounds when N changes and moves peer upload', () => {
    expect(distributionTimes(5).cs).toBe(500)
    expect(distributionTimes(10).cs).toBeGreaterThan(distributionTimes(5).cs)
    const moving = buildDistScene(5, 2000)
    expect(moving.stateId).toBe('l05-p2p-peer-upload')
    expect(moving.packets.some((packet) => packet.id === 'peer')).toBe(true)
  })

  it('requests the rarest chunk and looks up chord successors', () => {
    expect(buildBtScene(700, true).stateId).toBe('l05-bt-rarest-request')
    expect(buildBtScene(700, true).packets[0]?.label).toContain('3')
    expect(successor(6)).toBe(0)
    expect(buildChordScene(6, 3600).owner).toBe(0)
  })

  it('stalls the vod buffer only when jitter is injected', () => {
    let stalled = false
    for (let t = 0; t <= 8000; t += 100) {
      if (buildVodScene(t, true).stalled) stalled = true
    }
    let smoothStall = false
    for (let t = 0; t <= 8000; t += 100) {
      if (buildVodScene(t, false).stalled) smoothStall = true
    }
    expect(stalled).toBe(true)
    expect(smoothStall).toBe(false)
    const a = buildVodScene(1200, true)
    const b = buildVodScene(1200, true)
    expect(a.buffer).toBe(b.buffer)
  })
})
