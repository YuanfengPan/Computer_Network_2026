export interface ChecksumStep {
  index: number
  word: number
  raw: number
  carry: number
  folded: number
}

export function hex16(value: number): string {
  return value.toString(16).toUpperCase().padStart(4, '0')
}

export function bin16(value: number): string {
  return value.toString(2).padStart(16, '0')
}

export function foldAdd(sum: number, word: number): { raw: number; carry: number; folded: number } {
  const raw = sum + word
  const carry = raw > 0xffff ? 1 : 0
  const folded = (raw & 0xffff) + carry
  return { raw, carry, folded }
}

export function checksumSteps(words: number[]): ChecksumStep[] {
  const steps: ChecksumStep[] = []
  let sum = 0
  words.forEach((word, index) => {
    const added = foldAdd(sum, word)
    steps.push({ index, word, raw: added.raw, carry: added.carry, folded: added.folded })
    sum = added.folded
  })
  return steps
}

export function internetChecksum(words: number[]): { sum: number; checksum: number; steps: ChecksumStep[] } {
  const steps = checksumSteps(words)
  const sum = steps.length === 0 ? 0 : steps[steps.length - 1].folded
  return { sum, checksum: (~sum) & 0xffff, steps }
}

export const SLIDE_WORDS = [0xe666, 0xd555] as const

export const SLIDE_SUM = 0xbbbc
export const SLIDE_CHECKSUM = 0x4443

export interface UdpChecksumCase {
  srcIp: string
  dstIp: string
  srcPort: number
  dstPort: number
  data: string
  words: number[]
  checksum: number
}

function ipWords(ip: string): number[] {
  const parts = ip.split('.').map((item) => Number(item))
  return [((parts[0] ?? 0) << 8) | (parts[1] ?? 0), ((parts[2] ?? 0) << 8) | (parts[3] ?? 0)]
}

export function udpChecksumWords(options: {
  srcIp: string
  dstIp: string
  srcPort: number
  dstPort: number
  data: string
  checksumField?: number
}): number[] {
  const bytes = Array.from(options.data).map((char) => char.charCodeAt(0))
  if (bytes.length % 2 === 1) bytes.push(0)
  const udpLength = 8 + options.data.length
  const words = [
    ...ipWords(options.srcIp),
    ...ipWords(options.dstIp),
    0x0011,
    udpLength,
    options.srcPort,
    options.dstPort,
    udpLength,
    options.checksumField ?? 0,
  ]
  for (let i = 0; i < bytes.length; i += 2) {
    words.push(((bytes[i] ?? 0) << 8) | (bytes[i + 1] ?? 0))
  }
  return words
}

export const UDP_EXAMPLE: UdpChecksumCase = (() => {
  const base = {
    srcIp: '192.168.1.10',
    dstIp: '192.168.1.20',
    srcPort: 9157,
    dstPort: 6428,
    data: 'Hi',
  }
  const words = udpChecksumWords(base)
  const { checksum } = internetChecksum(words)
  return { ...base, words, checksum }
})()

export function receiverSum(wordsWithChecksum: number[]): number {
  return internetChecksum(wordsWithChecksum).sum
}
