import type { HostView, InjectFlags, Scene, SeqCell } from './types'

export function emptyFlags(): InjectFlags {
  return {
    loseNextPacket: false,
    loseNextAck: false,
    delayNextAck: false,
    corruptNextPacket: false,
  }
}

export function host(name: string, role: string, status: string, lines: string[], timer?: HostView['timer']): HostView {
  return { name, role, status, lines, timer: timer ?? null }
}

export function scene(
  caption: string,
  channel: string,
  sender: HostView,
  receiver: HostView,
  extra?: Partial<Pick<Scene, 'seq' | 'note'>>,
): Scene {
  return { caption, channel, sender, receiver, ...extra }
}

export function seqStrip(
  size: number,
  paint: (value: number) => SeqCell['tone'],
): SeqCell[] {
  return Array.from({ length: size }, (_, value) => ({ value, tone: paint(value) }))
}

export function consume(flags: InjectFlags, key: keyof InjectFlags): boolean {
  const hit = flags[key]
  flags[key] = false
  return hit
}
