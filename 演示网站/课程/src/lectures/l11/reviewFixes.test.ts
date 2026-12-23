import { describe, expect, it } from 'vitest'
import { streamScene } from './anim/streamScene'

describe('lecture 11 stream loss caption', () => {
  it('says the blue packet is lost at the same moment the canvas marks it lost', () => {
    const before = streamScene('tcp', 800)
    const blueBefore = before.packets.find((packet) => packet.id === 'b1')
    expect(blueBefore?.lost).not.toBe(true)
    expect(before.caption).not.toContain('已经丢失')

    const lostAt = 700 + (900 - 700) * 0.55
    const lost = streamScene('tcp', lostAt)
    const blue = lost.packets.find((packet) => packet.id === 'b1')
    expect(blue?.lost).toBe(true)
    expect(blue?.label).toContain('丢失')
    expect(lost.caption).toContain('已经丢失')
    expect(lost.events.some((event) => event.text.includes('丢失'))).toBe(true)
  })
})
