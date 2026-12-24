import type { ReactNode } from 'react'
import type { SlideCue } from './cue'

export interface PlayerEvent {
  id: string
  text: string
}

export interface PlayerShellProps {
  title: string
  caption: string
  playing: boolean
  canStep?: boolean
  timeMs?: number
  durationMs?: number
  canvas: ReactNode
  params?: ReactNode
  events: PlayerEvent[]
  onPlay: () => void
  onPause: () => void
  onStep: () => void
  onReset: () => void
  slide?: SlideCue
  stepId?: string
  stepQuestion?: ReactNode
}
