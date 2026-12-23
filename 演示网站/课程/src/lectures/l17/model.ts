export const CRC_D = '1010001101'
export const CRC_G = '110101'
export const CRC_R = '01110'
export const CRC_FRAME = '101000110101110'

export const STUFF_PAYLOAD = '0111110111110'
export const STUFF_FLAG = '01111110'

export interface CrcStep {
  index: number
  before: string
  after: string
  xored: boolean
  window: string
}

export function crcDivide(data: string, generator: string): { steps: CrcStep[]; remainder: string; dividend: string } {
  const r = generator.length - 1
  const dividend = data + '0'.repeat(r)
  const bits = dividend.split('')
  const steps: CrcStep[] = []
  for (let i = 0; i <= bits.length - generator.length; i += 1) {
    const before = bits.join('')
    const window = before.slice(i, i + generator.length)
    const xored = bits[i] === '1'
    if (xored) {
      for (let j = 0; j < generator.length; j += 1) {
        bits[i + j] = bits[i + j] === generator[j] ? '0' : '1'
      }
    }
    steps.push({ index: i, before, after: bits.join(''), xored, window })
  }
  return { steps, remainder: bits.slice(-r).join(''), dividend }
}

export function crcRemainder(frame: string, generator: string): string {
  const bits = frame.split('')
  for (let i = 0; i <= bits.length - generator.length; i += 1) {
    if (bits[i] === '1') {
      for (let j = 0; j < generator.length; j += 1) {
        bits[i + j] = bits[i + j] === generator[j] ? '0' : '1'
      }
    }
  }
  return bits.slice(-(generator.length - 1)).join('')
}

export interface StuffEvent {
  at: number
  bit: '0' | '1'
  stuffed: boolean
  ones: number
}

export function stuffBits(payload: string): { output: string; events: StuffEvent[] } {
  const events: StuffEvent[] = []
  let output = ''
  let ones = 0
  for (let i = 0; i < payload.length; i += 1) {
    const bit = payload[i] as '0' | '1'
    output += bit
    events.push({ at: i, bit, stuffed: false, ones: bit === '1' ? ones + 1 : 0 })
    if (bit === '1') {
      ones += 1
      if (ones === 5) {
        output += '0'
        events.push({ at: i, bit: '0', stuffed: true, ones: 5 })
        ones = 0
      }
    } else {
      ones = 0
    }
  }
  return { output, events }
}

export function destuffBits(stuffed: string): { payload: string; dropped: number[] } {
  let payload = ''
  const dropped: number[] = []
  let ones = 0
  for (let i = 0; i < stuffed.length; i += 1) {
    const bit = stuffed[i]
    if (ones === 5 && bit === '0') {
      dropped.push(i)
      ones = 0
      continue
    }
    payload += bit
    ones = bit === '1' ? ones + 1 : 0
  }
  return { payload, dropped }
}

export function backoffChoices(collisionCount: number): number[] {
  const n = Math.max(1, Math.min(10, collisionCount))
  const size = 2 ** n
  return Array.from({ length: size }, (_, index) => index)
}

export interface AlohaFrame {
  id: string
  station: 'A' | 'B'
  start: number
  end: number
  collided: boolean
}

export function pureAlohaFrames(bStarts: boolean, bStart: number): AlohaFrame[] {
  const a: AlohaFrame = { id: 'A1', station: 'A', start: 0.15, end: 0.55, collided: false }
  if (!bStarts) return [a]
  const b: AlohaFrame = { id: 'B1', station: 'B', start: bStart, end: bStart + 0.4, collided: false }
  const overlap = a.start < b.end && b.start < a.end
  return [
    { ...a, collided: overlap },
    { ...b, collided: overlap },
  ]
}

export function slottedAlohaFrames(sameSlot: boolean): AlohaFrame[] {
  const a: AlohaFrame = { id: 'A1', station: 'A', start: 0.08, end: 0.38, collided: sameSlot }
  const bStart = sameSlot ? 0.08 : 0.5
  const b: AlohaFrame = { id: 'B1', station: 'B', start: bStart, end: bStart + 0.3, collided: sameSlot }
  return [a, b]
}

export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function lerp(from: number, to: number, t: number): number {
  return from + (to - from) * clamp01(t)
}
