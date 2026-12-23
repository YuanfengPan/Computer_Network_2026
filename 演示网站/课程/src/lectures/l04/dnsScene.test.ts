import { describe, expect, it } from 'vitest'
import { buildDnsScene, buildMailScene } from './dnsScene'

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
})
