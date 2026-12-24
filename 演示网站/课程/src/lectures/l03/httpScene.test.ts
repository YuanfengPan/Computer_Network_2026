import { describe, expect, it } from 'vitest'
import { lecture03Questions } from './questions'
import { wrapSvgLabel } from './motion'
import { buildHttpScene, HTTP_HOST, HTTP_PACKET, type HttpMode } from './httpScene'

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
    expect(done.caption).toContain('3 次完整连接')
    const miss = buildHttpScene('proxy', 800, options)
    expect(miss.stateId).toBe('l03-proxy-miss-origin')
    expect(miss.packets.some((packet) => packet.label.includes('源站') || packet.x > 360)).toBe(true)
  })

  it('changes HTTP/1.0 caption and host status while a GET is in flight', () => {
    const handshake = buildHttpScene('v10', 200, options)
    const getFlight = buildHttpScene('v10', 1200, options)
    expect(handshake.caption).not.toBe(getFlight.caption)
    expect(getFlight.caption).toContain('GET /index.html')
    expect(getFlight.client).toContain('GET /index.html')
    expect(getFlight.packets.some((packet) => packet.label.includes('GET index.html'))).toBe(true)
  })

  it('keeps packet labels clear of host boxes and binds at least four diagram states', () => {
    const modes: HttpMode[] = ['v10', 'v11', 'pipe', 'h2', 'cookie', 'proxy']
    const hosts = [
      { x: 92, y: HTTP_HOST.top + HTTP_HOST.height / 2 },
      { x: 360, y: HTTP_HOST.top + HTTP_HOST.height / 2 },
      { x: 628, y: HTTP_HOST.top + HTTP_HOST.height / 2 },
    ]
    for (const mode of modes) {
      for (const revisit of [false, true]) {
        for (const cacheHit of [false, true]) {
          for (const modified of [false, true]) {
            const options = { revisit, cacheHit, modified }
            const duration = buildHttpScene(mode, 0, options).durationMs
            for (let timeMs = 0; timeMs <= duration; timeMs += 50) {
              const scene = buildHttpScene(mode, timeMs, options)
              const activeHosts = mode === 'proxy' ? hosts : hosts.filter((host) => host.x !== 360)
              for (const packet of scene.packets) {
                for (const host of activeHosts) {
                  const hit =
                    packet.x + HTTP_PACKET.halfW > host.x - HTTP_HOST.halfW &&
                    packet.x - HTTP_PACKET.halfW < host.x + HTTP_HOST.halfW &&
                    packet.y + HTTP_PACKET.halfH > host.y - HTTP_HOST.height / 2 &&
                    packet.y - HTTP_PACKET.halfH < host.y + HTTP_HOST.height / 2
                  expect(hit, `${mode} ${timeMs} ${packet.label}`).toBe(false)
                }
              }
            }
          }
        }
      }
    }
    const done = buildHttpScene('v10', 20000, { revisit: false, cacheHit: false, modified: false })
    const lines = wrapSvgLabel(done.client, HTTP_HOST.halfW * 2 - 16, 12)
    expect(lines.length).toBeGreaterThan(1)
    expect(lines.join('')).toContain('a.jpg')
    expect(lines.some((line) => line.includes('a.jpg'))).toBe(true)
    expect(lines.some((line) => line.includes('b.jpg'))).toBe(true)
    expect(lecture03Questions.filter((question) => question.kind === 'diagram')).toHaveLength(4)
  })
})
