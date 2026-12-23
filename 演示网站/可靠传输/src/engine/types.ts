export type HostId = 'sender' | 'receiver'

export type PacketKind = 'data' | 'ack' | 'nak'

export interface Flight {
  id: string
  label: string
  kind: PacketKind
  from: HostId
  progress: number
  stagger?: number
  lost?: boolean
  delayed?: boolean
  corrupt?: boolean
}

export interface HostView {
  name: string
  role: string
  status: string
  lines: string[]
  timer?: { label: string; ratio: number } | null
}

export interface SeqCell {
  value: number
  tone: 'idle' | 'sent' | 'acked' | 'window' | 'recv' | 'buffer' | 'expected'
}

export interface Scene {
  caption: string
  channel: string
  sender: HostView
  receiver: HostView
  seq?: SeqCell[]
  note?: string
}

export interface StepResult {
  caption: string
  durationMs: number
  flights: Omit<Flight, 'progress'>[]
  log: string
  sceneAfter: Scene
}

export interface InjectFlags {
  loseNextPacket: boolean
  loseNextAck: boolean
  delayNextAck: boolean
  corruptNextPacket: boolean
}

export interface Simulator {
  reset: () => void
  scene: () => Scene
  next: (flags: InjectFlags) => StepResult | null
  done: () => boolean
}
