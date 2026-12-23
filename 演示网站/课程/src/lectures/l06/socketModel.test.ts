import { describe, expect, it } from 'vitest'
import { socketDuration, socketView } from './socketModel'

describe('socketView', () => {
  it('moves the UDP request as time advances and freezes when time stops', () => {
    const early = socketView(4600, 'udp', 'none')
    const later = socketView(5200, 'udp', 'none')
    const frozen = socketView(5200, 'udp', 'none')
    const reqEarly = early.packets.find((item) => item.id === 'udp-req')
    const reqLater = later.packets.find((item) => item.id === 'udp-req')
    expect(reqEarly).toBeTruthy()
    expect(reqLater).toBeTruthy()
    expect(reqLater!.x).toBeGreaterThan(reqEarly!.x)
    expect(frozen.packets.find((item) => item.id === 'udp-req')!.x).toBe(reqLater!.x)
  })

  it('drops the datagram when the server never binds port 8000', () => {
    const view = socketView(6400, 'udp', 'server-unbound')
    expect(view.stateId).toBe('l06-udp-no-socket')
    expect(view.packets.some((item) => item.dropped)).toBe(true)
    expect(view.server.port).not.toBe('8000')
    expect(view.client.port).toBe('45000')
    const dropped = view.packets.find((item) => item.dropped)
    expect(dropped!.x + 74).toBeLessThan(488)
    expect(dropped!.label).toContain('hello 到8000')
  })

  it('keeps assigned client ports inside the slide range', () => {
    const udp = socketView(7000, 'udp', 'none')
    const second = socketView(14200, 'tcp', 'second-client')
    expect(Number(udp.client.port)).toBeGreaterThanOrEqual(1024)
    expect(Number(udp.client.port)).toBeLessThanOrEqual(50000)
    expect(Number(second.client.port)).toBeGreaterThanOrEqual(1024)
    expect(Number(second.client.port)).toBeLessThanOrEqual(50000)
  })

  it('returns a new connection descriptor after TCP accept', () => {
    const view = socketView(6600, 'tcp', 'none')
    expect(view.stateId).toBe('l06-tcp-accept-returned')
    expect(view.server.fd).toContain('connfd 4')
  })

  it('refuses connect when the server has not listened', () => {
    const view = socketView(5800, 'tcp', 'connect-before-listen')
    expect(view.stateId).toBe('l06-tcp-connect-refused')
    expect(view.client.status).toBe('连接失败')
    const dropped = view.packets.find((item) => item.dropped)
    expect(dropped!.x + 74).toBeLessThan(488)
  })

  it('keeps durations positive', () => {
    expect(socketDuration('udp', 'none')).toBeGreaterThan(1000)
    expect(socketDuration('tcp', 'second-client')).toBeGreaterThan(socketDuration('tcp', 'none'))
  })
})
