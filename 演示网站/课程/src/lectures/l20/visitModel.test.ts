import { describe, expect, it } from 'vitest'
import { visitDuration, visitView } from './visitModel'

function statesOf(scenario: 'full' | 'arp-drop' | 'arp-cached'): Set<string> {
  const duration = visitDuration(scenario)
  const seen = new Set<string>()
  for (let time = 0; time <= duration; time += 100) {
    seen.add(visitView(time, scenario).stateId)
  }
  return seen
}

describe('lecture 20 visit model', () => {
  it('walks the five courseware stages in the default scene', () => {
    const seen = statesOf('full')
    expect(seen.has('l20-start')).toBe(true)
    expect(seen.has('l20-dhcp-discover-flight')).toBe(true)
    expect(seen.has('l20-dhcp-offer-learned')).toBe(true)
    expect(seen.has('l20-arp-query-flight')).toBe(true)
    expect(seen.has('l20-dns-query-flight')).toBe(true)
    expect(seen.has('l20-tcp-synack-flight')).toBe(true)
    expect(seen.has('l20-page-displayed')).toBe(true)
    expect(visitView(visitDuration('full'), 'full').pageShown).toBe(true)
  })

  it('stops before DNS when the ARP reply is dropped', () => {
    const seen = statesOf('arp-drop')
    expect(seen.has('l20-arp-reply-dropped')).toBe(true)
    expect(seen.has('l20-dns-query-flight')).toBe(false)
    expect(visitView(visitDuration('arp-drop'), 'arp-drop').pageShown).toBe(false)
    const dropped = visitView(visitDuration('arp-drop') - 200, 'arp-drop')
    expect(dropped.caption).toContain('网关 MAC')
  })

  it('skips the ARP broadcast when the gateway MAC is already cached', () => {
    const seen = statesOf('arp-cached')
    expect(seen.has('l20-arp-cached')).toBe(true)
    expect(seen.has('l20-arp-query-flight')).toBe(false)
    expect(seen.has('l20-dns-query-flight')).toBe(true)
  })

  it('moves a packet between two sampled times and keeps the clock advancing', () => {
    const early = visitView(1200, 'full')
    const later = visitView(1600, 'full')
    expect(early.packets.length).toBeGreaterThan(0)
    expect(later.packets[0]?.x).not.toBe(early.packets[0]?.x)
    expect(later.clockLabel).not.toBe(early.clockLabel)
  })

  it('keeps subtitles, host state, and the event log on the same in-flight moment', () => {
    const discover = visitView(2500, 'full')
    expect(discover.packets.some((packet) => packet.id === 'discover-2')).toBe(true)
    expect(discover.caption).not.toContain('路由器收到')
    expect(discover.events.at(-1)?.text).toContain('Discover')

    const ack = visitView(12800, 'full')
    expect(ack.packets.some((packet) => packet.id === 'ack-2')).toBe(true)
    expect(ack.hostLines.join(' ')).toContain('等待 Request / ACK')
    expect(ack.caption).not.toContain('主机收到 DHCP ACK')
    expect(ack.caption).toContain('尚未收到')
    expect(ack.events.at(-1)?.text).toContain('正在交给主机')

    const arp = visitView(19800, 'full')
    expect(arp.packets.some((packet) => packet.id === 'arp-r-2')).toBe(true)
    expect(arp.hostLines.join(' ')).toContain('网关 MAC：未知')
    expect(arp.caption).not.toContain('主机记下网关 MAC')
    expect(arp.events.at(-1)?.text).toContain('正在交给主机')

    const synack = visitView(39800, 'full')
    expect(synack.packets.some((packet) => packet.id === 'synack-3')).toBe(true)
    expect(synack.caption).not.toContain('主机收到 SYNACK')
    expect(synack.caption).toContain('尚未收到')
    expect(synack.events.at(-1)?.text).toContain('正在交给主机')
  })

  it('keeps the arriving DNS query off the router text', () => {
    const view = visitView(26600, 'full')
    const packet = view.packets.find((item) => item.id === 'dns-q-3')
    expect(packet).toBeTruthy()
    const left = (packet?.x ?? 0) - 92
    const right = (packet?.x ?? 0) + 92
    const top = (packet?.y ?? 0) - 22
    const bottom = (packet?.y ?? 0) + 18
    const overlapsRouter = left < 630 && right > 450 && top < 198 && bottom > 48
    expect(overlapsRouter).toBe(false)
  })
})
