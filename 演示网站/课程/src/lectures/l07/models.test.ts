import { describe, expect, it } from 'vitest'
import { SLIDE_CHECKSUM, SLIDE_SUM, UDP_EXAMPLE, internetChecksum } from './checksum'
import { checksumView } from './checksumModel'
import { demuxView } from './demuxModel'

describe('lecture 07 models', () => {
  it('matches the slide checksum example', () => {
    const result = internetChecksum([0xe666, 0xd555])
    expect(result.sum).toBe(SLIDE_SUM)
    expect(result.checksum).toBe(SLIDE_CHECKSUM)
  })

  it('accepts the UDP example at the receiver', () => {
    const words = [...UDP_EXAMPLE.words]
    words[9] = UDP_EXAMPLE.checksum
    expect(internetChecksum(words).sum).toBe(0xffff)
  })

  it('delivers both UDP datagrams to the selected destination port', () => {
    const view = demuxView(6000, 'udp', 5775, false)
    expect(view.stateId).toBe('l07-deliver-5775')
    expect(view.sockets.find((item) => item.id === 'sock-5775')?.active).toBe(true)
    expect(view.sockets.find((item) => item.id === 'sock-6428')?.active).toBe(false)
  })

  it('drops datagrams sent to a port with no socket', () => {
    const view = demuxView(6200, 'udp', 9999, false)
    expect(view.stateId).toBe('l07-drop-9999')
    expect(view.packets.every((item) => item.dropped)).toBe(true)
    expect(view.packets.map((item) => item.label)).toEqual(['9157至9999 ×', '5775至9999 ×'])
    expect(view.packets.every((item) => item.x + 66 < 516)).toBe(true)
  })

  it('matches the slide process and port assignment', () => {
    const view = demuxView(0, 'udp', 6428, false)
    expect(view.sockets.map((item) => `${item.title} ${item.portLabel}`)).toEqual([
      '进程 P3 UDP 6428',
      '进程 P1 UDP 5775',
      '进程 P4 UDP 9157',
    ])
  })

  it('moves packets while time advances and keeps the same x when time is unchanged', () => {
    const a = demuxView(2000, 'udp', 6428, false)
    const b = demuxView(2800, 'udp', 6428, false)
    const again = demuxView(2800, 'udp', 6428, false)
    const pa = a.packets.find((item) => item.id === 'udp-a')
    const pb = b.packets.find((item) => item.id === 'udp-a')
    expect(pb!.x).toBeGreaterThan(pa!.x)
    expect(again.packets.find((item) => item.id === 'udp-a')!.x).toBe(pb!.x)
    expect(b.packets).toHaveLength(2)
  })

  it('shows receiver success and address failure for checksum scenes', () => {
    expect(checksumView(8000, 'slide', 'none').stateId).toBe('l07-ck-receiver-ffff')
    expect(checksumView(8000, 'udp', 'bit-flip').stateId).toBe('l07-udpck-receiver-bad')
    expect(checksumView(8000, 'slide', 'paired-flip').stateId).toBe('l07-ck-paired-miss')
  })
})
