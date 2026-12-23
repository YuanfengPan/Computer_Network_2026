import { describe, expect, it } from 'vitest'
import { congestionScene } from './anim/congestionScene'
import { flowScene } from './anim/flowScene'
import { handshakeScene } from './anim/handshakeScene'

describe('lecture 09 review fixes', () => {
  it('reaches a zero receive window before the probe, with matching caption and ACK', () => {
    const params = { readEveryMs: 800, pauseReads: true }
    let zeroAt = -1
    let probeAt = -1
    for (let timeMs = 0; timeMs <= 16000; timeMs += 50) {
      const scene = flowScene(params, timeMs)
      expect(scene.rwnd).toBe(Math.max(0, scene.bufferSize - (scene.lastRcvd - scene.lastRead)))
      if (scene.rwnd === 0 && zeroAt < 0) zeroAt = timeMs
      const probe = scene.packets.find((packet) => packet.id === 'probe' && packet.visible)
      if (probe && probeAt < 0) probeAt = timeMs
      if (scene.rwnd === 0) {
        expect(scene.caption).toContain('窗口')
        expect(scene.caption.includes('变为 0') || scene.caption.includes('窗口 0') || scene.caption.includes('窗口仍为 0') || scene.caption.includes('仍为 0') || scene.stateId !== 'l09-flow-open').toBe(true)
      }
      const zeroAck = scene.packets.find((packet) => packet.visible && packet.label.includes('窗口=0'))
      if (zeroAck) expect(scene.rwnd).toBe(0)
    }
    expect(zeroAt).toBeGreaterThan(0)
    expect(probeAt).toBeGreaterThan(zeroAt)
    const zero = flowScene(params, zeroAt)
    expect(zero.rwnd).toBe(0)
    expect(zero.caption).toMatch(/窗口.*0|0/)
    const probe = flowScene(params, probeAt)
    expect(probe.rwnd).toBe(0)
    expect(probe.stateId).toBe('l09-flow-probe')
  })

  it('slides the read boundary forward as the application reads', () => {
    const params = { readEveryMs: 800, pauseReads: false }
    const early = flowScene(params, 0)
    let laterRead = early.lastRead
    for (let timeMs = 0; timeMs <= 12000; timeMs += 100) {
      laterRead = Math.max(laterRead, flowScene(params, timeMs).lastRead)
    }
    expect(laterRead).toBeGreaterThan(early.lastRead)
  })

  it('delivers the delayed two-way request only after the client ends and the server forgets', () => {
    const mid = handshakeScene('two-fail', 3600)
    expect(mid.caption).toContain('仍')
    expect(mid.events.some((event) => event.text.includes('这时才到达'))).toBe(false)
    expect(mid.serverState).toBe('ESTAB')

    const ended = handshakeScene('two-fail', 6400)
    expect(ended.clientState).toBe('CLOSED')
    expect(ended.caption).toContain('客户已经结束')

    const forgotten = handshakeScene('two-fail', 7400)
    expect(forgotten.serverState).toBe('已释放')
    expect(forgotten.caption).toContain('尚未到达')
    expect(forgotten.events.some((event) => event.text.includes('这时才到达'))).toBe(false)

    const arrived = handshakeScene('two-fail', 8600)
    expect(arrived.caption).toContain('这时才到达')
    expect(arrived.events.at(-1)?.text).toContain('这时才到达')
    expect(arrived.clientState).toBe('CLOSED')
  })

  it('keeps the server in SYN_RCVD when an old SYN arrives', () => {
    const waiting = handshakeScene('old-syn', 3900)
    expect(waiting.serverState).toBe('SYN_RCVD')
    expect(waiting.caption).toContain('SYN_RCVD')
    const established = handshakeScene('old-syn', 5800)
    expect(established.serverState).toBe('ESTAB')
    const later = handshakeScene('old-syn', 6400)
    expect(later.serverState).toBe('ESTAB')
  })

  it('draws the congestion curve only through the current window and agrees after timeout', () => {
    const start = congestionScene('reno', 'timeout', 0)
    expect(start.points.every((point) => point.t <= 0)).toBe(true)
    expect(start.points.at(-1)?.cwnd).toBe(start.cwnd)

    let timeoutAt = -1
    for (let timeMs = 0; timeMs <= 40000; timeMs += 50) {
      const scene = congestionScene('reno', 'timeout', timeMs)
      expect(scene.points.every((point) => point.t <= timeMs)).toBe(true)
      expect(scene.points.at(-1)?.cwnd).toBe(scene.cwnd)
      if (scene.stateId === 'l09-cc-timeout' && timeoutAt < 0) timeoutAt = timeMs
      const visible = scene.packets.filter((packet) => packet.visible)
      for (let i = 0; i < visible.length; i += 1) {
        for (let j = i + 1; j < visible.length; j += 1) {
          const sameLane = Math.abs(visible[i].y - visible[j].y) < 20
          if (sameLane) expect(Math.abs(visible[i].x - visible[j].x)).toBeGreaterThan(150)
        }
      }
    }
    expect(timeoutAt).toBeGreaterThan(0)
    const after = congestionScene('reno', 'timeout', timeoutAt)
    expect(after.cwnd).toBe(1)
    expect(after.caption).toContain('cwnd 回到 1')
    const before = congestionScene('reno', 'timeout', timeoutAt - 50)
    expect(before.cwnd).toBeGreaterThan(1)
    expect(before.caption).not.toContain('回到 1')
  })

  it('enters Reno fast recovery with the slide values', () => {
    let found = false
    for (let timeMs = 0; timeMs <= 40000; timeMs += 50) {
      const scene = congestionScene('reno', 'dupack', timeMs)
      if (scene.stateId === 'l09-cc-reno-fr') {
        expect(scene.ssthresh).toBe(4)
        expect(scene.cwnd).toBe(7)
        found = true
        break
      }
    }
    expect(found).toBe(true)
  })
})
