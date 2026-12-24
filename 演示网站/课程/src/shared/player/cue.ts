export interface SlideCue {
  page: number
  src: string
  alt: string
}

export interface TimedCue {
  id: string
  startMs: number
  endMs: number
}

/** Pick the cue that contains `timeMs`. The last cue also covers the duration endpoint. */
export function cueAt<T extends TimedCue>(cues: readonly T[], timeMs: number): T {
  if (cues.length === 0) {
    throw new Error('步骤表不能为空')
  }
  const time = Number.isFinite(timeMs) ? timeMs : 0
  for (let index = 0; index < cues.length; index += 1) {
    const cue = cues[index]
    const last = index === cues.length - 1
    if (time >= cue.startMs && (time < cue.endMs || (last && time <= cue.endMs))) {
      return cue
    }
  }
  if (time < cues[0].startMs) return cues[0]
  return cues[cues.length - 1]
}

export function cueCoverageErrors(cues: readonly TimedCue[], durationMs: number): string[] {
  const errors: string[] = []
  if (cues.length === 0) return ['步骤表不能为空']
  if (cues[0].startMs !== 0) errors.push(`第一步应从 0 开始，实际是 ${cues[0].startMs}`)
  for (let index = 0; index < cues.length; index += 1) {
    const cue = cues[index]
    if (cue.endMs < cue.startMs) errors.push(`${cue.id} 结束早于开始`)
    if (index > 0 && cue.startMs !== cues[index - 1].endMs) {
      errors.push(`${cues[index - 1].id} 与 ${cue.id} 之间有空隙或重叠`)
    }
  }
  const last = cues[cues.length - 1]
  if (last.endMs !== durationMs) {
    errors.push(`最后一步应结束于 ${durationMs}，实际是 ${last.endMs}`)
  }
  return errors
}
