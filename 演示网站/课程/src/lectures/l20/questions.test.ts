import { describe, expect, it } from 'vitest'
import { checkAnswer } from '../../shared'
import { questions20 } from './questions'

describe('lecture 20 questions', () => {
  it('has 12 questions with explanations and slide sources', () => {
    expect(questions20).toHaveLength(12)
    for (const question of questions20) {
      expect(question.explanation.length).toBeGreaterThan(8)
      expect(question.source.file).toContain('综合例子')
    }
  })

  it('ties at least four questions to an animation state', () => {
    const bound = questions20.filter((question) => question.kind === 'diagram')
    expect(bound.length).toBeGreaterThanOrEqual(4)
  })

  it('marks RIP and OSPF details as not an exam focus', () => {
    const question = questions20.find((item) => item.id === 'l20-q6')
    expect(question?.examTag).toBe('了解')
  })

  it('grades the DHCP address question and rejects a wrong diagram state', () => {
    const question = questions20.find((item) => item.id === 'l20-q8')
    expect(question?.kind).toBe('diagram')
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l20-dhcp-discover-flight',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(question!, {
        kind: 'diagram',
        stateId: 'l20-start',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(false)
  })
})
