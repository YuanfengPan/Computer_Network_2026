import { describe, expect, it } from 'vitest'
import { cueAt, cueCoverageErrors } from './cue'

const cues = [
  { id: 'a', startMs: 0, endMs: 100 },
  { id: 'b', startMs: 100, endMs: 250 },
  { id: 'c', startMs: 250, endMs: 400 },
]

describe('playback cue lookup', () => {
  it('returns the step that contains the same playback time', () => {
    expect(cueAt(cues, 0).id).toBe('a')
    expect(cueAt(cues, 99).id).toBe('a')
    expect(cueAt(cues, 100).id).toBe('b')
    expect(cueAt(cues, 250).id).toBe('c')
    expect(cueAt(cues, 400).id).toBe('c')
  })

  it('reports gaps so slide, caption, and question cannot drift', () => {
    expect(cueCoverageErrors(cues, 400)).toEqual([])
    expect(cueCoverageErrors([{ id: 'a', startMs: 0, endMs: 50 }, { id: 'b', startMs: 80, endMs: 100 }], 100).length).toBeGreaterThan(0)
  })
})
