import { describe, expect, it } from 'vitest'
import { checkAnswer } from '../../shared'
import { questions07 } from './questions'

describe('lecture 07 questions', () => {
  it('has 12 questions with explanations', () => {
    expect(questions07).toHaveLength(12)
    expect(questions07.filter((item) => item.kind === 'diagram').length).toBeGreaterThanOrEqual(4)
    for (const question of questions07) {
      expect(question.source.file).toContain('UDP')
      expect(question.explanation.length).toBeGreaterThan(8)
    }
  })

  it('grades the checksum calculation', () => {
    const question = questions07.find((item) => item.id === 'l07-q5')
    expect(
      checkAnswer(question!, {
        kind: 'calc',
        value: 17475,
        intermediates: { sum: 48060 },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(question!, {
        kind: 'calc',
        value: 17474,
        intermediates: { sum: 48060 },
      }).correct,
    ).toBe(false)
  })

  it('rejects a diagram answer when the demo state does not match', () => {
    const question = questions07.find((item) => item.id === 'l07-q8')
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l07-deliver-5775',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l07-demux-ready',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(false)
  })
})
