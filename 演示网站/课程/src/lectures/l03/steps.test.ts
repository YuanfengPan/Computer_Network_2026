import { describe, expect, it } from 'vitest'
import { cueCoverageErrors } from '../../shared/player/cue'
import { checkAnswer } from '../../shared'
import { buildHttpScene, httpDuration, type HttpMode } from './httpScene'
import { httpStepAt, httpSteps } from './steps'

const modes: { mode: HttpMode; options: { revisit: boolean; cacheHit: boolean; modified: boolean } }[] = [
  { mode: 'v10', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'v11', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'pipe', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'h2', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'cookie', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'cookie', options: { revisit: true, cacheHit: false, modified: false } },
  { mode: 'proxy', options: { revisit: false, cacheHit: false, modified: false } },
  { mode: 'proxy', options: { revisit: false, cacheHit: true, modified: false } },
  { mode: 'proxy', options: { revisit: false, cacheHit: true, modified: true } },
]

describe('lecture 03 playback steps', () => {
  it('covers every mode timeline and keeps caption, slide, canvas status, and question on one time', () => {
    for (const item of modes) {
      const duration = httpDuration(item.mode, item.options)
      const steps = httpSteps(item.mode, item.options)
      expect(cueCoverageErrors(steps, duration), item.mode).toEqual([])
      const captions = new Set(steps.map((step) => step.caption))
      expect(captions.size, `${item.mode} captions`).toBe(steps.length)
      for (let timeMs = 0; timeMs <= duration; timeMs += 50) {
        const step = httpStepAt(item.mode, timeMs, item.options)
        const scene = buildHttpScene(item.mode, timeMs, item.options)
        expect(scene.caption).toBe(step.caption)
        expect(scene.client).toBe(step.client)
        expect(scene.server).toBe(step.server)
        expect(step.slide.page).toBeGreaterThan(0)
        expect(step.question.stem.length).toBeGreaterThan(4)
      }
    }
  })

  it('splits HTTP/1.0 into handshake, GET, response, close, then the three-connection ending', () => {
    const options = { revisit: false, cacheHit: false, modified: false }
    expect(httpStepAt('v10', 0, options).id).toBe('v10-o0-hs')
    expect(httpStepAt('v10', 1200, options).id).toBe('v10-o0-get')
    expect(httpStepAt('v10', 1200, options).caption).toContain('GET /index.html')
    expect(httpStepAt('v10', 1200, options).slide.page).toBe(43)
    expect(httpStepAt('v10', 1600, options).id).toBe('v10-o0-resp')
    expect(httpStepAt('v10', 2200, options).id).toBe('v10-o0-close')
    expect(httpStepAt('v10', 3700, options).caption).toContain('a.jpg')
    expect(httpStepAt('v10', 7500, options).id).toBe('v10-done')
    expect(httpStepAt('v10', 200, options).caption).not.toBe(httpStepAt('v10', 1200, options).caption)
    expect(buildHttpScene('v10', 200, options).server).not.toBe(buildHttpScene('v10', 1200, options).server)
  })

  it('grades a step question and treats a fill answer for the in-flight GET as correct', () => {
    const step = httpStepAt('v10', 1200, { revisit: false, cacheHit: false, modified: false })
    const checked = checkAnswer(step.question, { kind: 'fill', value: 'index.html' })
    expect(checked.correct).toBe(true)
    const wrong = checkAnswer(step.question, { kind: 'fill', value: 'b.jpg' })
    expect(wrong.correct).toBe(false)
  })
})
