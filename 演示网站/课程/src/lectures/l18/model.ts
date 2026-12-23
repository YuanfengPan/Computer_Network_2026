export interface MacEntry {
  mac: string
  port: number
  age: number
}

export interface SwitchFrame {
  src: string
  dst: string
  inPort: number
}

export interface SwitchResult {
  table: MacEntry[]
  action: 'flood' | 'forward' | 'filter'
  outPorts: number[]
  learned: string
}

export const HOSTS = {
  A: { mac: 'MAC-A', port: 1 },
  B: { mac: 'MAC-B', port: 2 },
  C: { mac: 'MAC-C', port: 3 },
} as const

export function applyFrame(table: MacEntry[], frame: SwitchFrame, now: number, aging = 300): SwitchResult {
  const next = table
    .filter((entry) => now - entry.age <= aging)
    .map((entry) => ({ ...entry }))
  const existing = next.find((entry) => entry.mac === frame.src)
  if (existing) {
    existing.port = frame.inPort
    existing.age = now
  } else {
    next.push({ mac: frame.src, port: frame.inPort, age: now })
  }

  if (frame.dst === 'FF-FF-FF-FF-FF-FF') {
    return {
      table: next,
      action: 'flood',
      outPorts: [1, 2, 3].filter((port) => port !== frame.inPort),
      learned: frame.src,
    }
  }

  const dest = next.find((entry) => entry.mac === frame.dst)
  if (!dest) {
    return {
      table: next,
      action: 'flood',
      outPorts: [1, 2, 3].filter((port) => port !== frame.inPort),
      learned: frame.src,
    }
  }
  if (dest.port === frame.inPort) {
    return { table: next, action: 'filter', outPorts: [], learned: frame.src }
  }
  return { table: next, action: 'forward', outPorts: [dest.port], learned: frame.src }
}

export function learningScript(broadcast: boolean): SwitchFrame[] {
  if (broadcast) {
    return [
      { src: 'MAC-A', dst: 'FF-FF-FF-FF-FF-FF', inPort: 1 },
      { src: 'MAC-B', dst: 'MAC-A', inPort: 2 },
    ]
  }
  return [
    { src: 'MAC-A', dst: 'MAC-B', inPort: 1 },
    { src: 'MAC-B', dst: 'MAC-A', inPort: 2 },
    { src: 'MAC-A', dst: 'MAC-B', inPort: 1 },
  ]
}

export function runLearning(broadcast: boolean): SwitchResult[] {
  let table: MacEntry[] = []
  return learningScript(broadcast).map((frame, index) => {
    const result = applyFrame(table, frame, index + 1)
    table = result.table
    return result
  })
}

export const CROSS = {
  aIp: '111.111.111.111',
  aMac: '74-29-9C-E8-FF-55',
  rLeftIp: '111.111.111.110',
  rLeftMac: 'E6-E9-00-17-BB-4B',
  rRightIp: '222.222.222.220',
  rRightMac: '1A-23-F9-CD-06-9B',
  bIp: '222.222.222.222',
  bMac: '49-BD-D2-C7-56-2A',
}

export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function lerp(from: number, to: number, t: number): number {
  return from + (to - from) * clamp01(t)
}
