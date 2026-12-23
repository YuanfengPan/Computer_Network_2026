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
})
