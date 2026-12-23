import { describe, expect, it } from 'vitest'
import { checkAnswer } from '../../shared'
import { questions06 } from './questions'

describe('lecture 06 questions', () => {
  it('has 8 questions with answers and sources', () => {
    expect(questions06).toHaveLength(8)
    for (const question of questions06) {
      expect(question.explanation.length).toBeGreaterThan(8)
      expect(question.source.file).toContain('Socket')
    }
  })

  it('grades a correct bind question and rejects a wrong one', () => {
    const question = questions06.find((item) => item.id === 'l06-q2')
    expect(question).toBeTruthy()
    expect(checkAnswer(question!, { kind: 'single', value: 'B' }).correct).toBe(true)
    expect(checkAnswer(question!, { kind: 'single', value: 'A' }).correct).toBe(false)
  })

  it('requires the TCP server call order', () => {
    const question = questions06.find((item) => item.id === 'l06-q4')
    expect(
      checkAnswer(question!, { kind: 'order', value: ['socket', 'bind', 'listen', 'accept'] }).correct,
    ).toBe(true)
    expect(
      checkAnswer(question!, { kind: 'order', value: ['socket', 'listen', 'bind', 'accept'] }).correct,
    ).toBe(false)
  })

  it('ties at least four questions to a demo state', () => {
    const bound = questions06.filter((item) => item.kind === 'diagram')
    expect(bound.length).toBeGreaterThanOrEqual(4)
    expect(bound.map((item) => (item.kind === 'diagram' ? item.boundState : ''))).toEqual(
      expect.arrayContaining([
        'l06-tcp-accept-returned',
        'l06-udp-no-socket',
        'l06-tcp-accept-blocked',
        'l06-udp-server-got',
      ]),
    )
  })

  it('binds the accept diagram question to the demo state', () => {
    const question = questions06.find((item) => item.id === 'l06-q5')
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l06-tcp-accept-returned',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l06-start',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(false)
  })
})
