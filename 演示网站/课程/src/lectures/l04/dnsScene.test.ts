import { describe, expect, it } from 'vitest'
import { lecture04Questions } from './questions'
import {
  buildDnsScene,
  buildMailScene,
  DNS_NODE_BOX,
  DNS_NODES,
  DNS_PACKET,
  MAIL_NODE_BOX,
  MAIL_NODES,
  MAIL_PACKET,
} from './dnsScene'

describe('lecture 04 scenes', () => {
  it('moves the iterative query and freezes at a given time', () => {
    const a = buildDnsScene('iterative', false, false, 600)
    const b = buildDnsScene('iterative', false, false, 800)
    const frozen = buildDnsScene('iterative', false, false, 800)
    expect(a.packets[0]?.x).not.toBe(b.packets[0]?.x)
    expect(frozen.packets[0]).toEqual(b.packets[0])
    expect(buildDnsScene('iterative', false, false, 1100).stateId).toBe('l04-iterative-root-referral')
  })

  it('keeps mail on the server after IMAP and reports SMTP 250 in flight', () => {
    expect(buildMailScene('smtp', 2700).stateId).toBe('l04-smtp-250')
    expect(buildMailScene('imap', 4500).mailbox).toContain('邮箱')
    expect(buildDnsScene('iterative', true, true, 900).stateId).toBe('l04-dns-cache-hit')
  })

  it('keeps query and mail labels clear of host boxes', () => {
    const dnsNodes = Object.values(DNS_NODES)
    for (const mode of ['iterative', 'recursive'] as const) {
      for (const cache of [false, true]) {
        const duration = buildDnsScene(mode, cache, cache, 0).durationMs
        for (let timeMs = 0; timeMs <= duration; timeMs += 50) {
          for (const packet of buildDnsScene(mode, cache, cache, timeMs).packets) {
            for (const node of dnsNodes) {
              const hit =
                packet.x + DNS_PACKET.halfW > node.x - DNS_NODE_BOX.halfW &&
                packet.x - DNS_PACKET.halfW < node.x + DNS_NODE_BOX.halfW &&
                packet.y + DNS_PACKET.halfH > node.y - DNS_NODE_BOX.halfH &&
                packet.y - DNS_PACKET.halfH < node.y + DNS_NODE_BOX.halfH
              expect(hit, `${mode} ${timeMs} ${packet.label}`).toBe(false)
            }
          }
        }
      }
    }
    const mailNodes = Object.values(MAIL_NODES)
    for (const mode of ['smtp', 'pop3', 'imap'] as const) {
      const duration = buildMailScene(mode, 0).durationMs
      for (let timeMs = 0; timeMs <= duration; timeMs += 50) {
        const scene = buildMailScene(mode, timeMs)
        expect(scene.bobSrv.length).toBeLessThanOrEqual(6)
        for (const packet of scene.packets) {
          for (const node of mailNodes) {
            const hit =
              packet.x + MAIL_PACKET.halfW > node.x - MAIL_NODE_BOX.halfW &&
              packet.x - MAIL_PACKET.halfW < node.x + MAIL_NODE_BOX.halfW &&
              packet.y + MAIL_PACKET.halfH > node.y - MAIL_NODE_BOX.halfH &&
              packet.y - MAIL_PACKET.halfH < node.y + MAIL_NODE_BOX.halfH
            expect(hit, `${mode} ${timeMs} ${packet.label}`).toBe(false)
          }
        }
      }
    }
    expect(buildDnsScene('iterative', false, false, 4000).stateId).toBe('l04-iterative-done')
    expect(lecture04Questions.filter((question) => question.kind === 'diagram')).toHaveLength(4)
  })
})
