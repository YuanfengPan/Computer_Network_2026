import { describe, expect, it } from 'vitest'
import { checkAnswer } from '../../shared'
import { questions21 } from './questions'

describe('lecture 21 questions', () => {
  it('has 12 questions with explanations and slide sources', () => {
    expect(questions21).toHaveLength(12)
    for (const question of questions21) {
      expect(question.explanation.length).toBeGreaterThan(8)
      expect(question.source.file).toContain('考试答题注意事项')
    }
  })

  it('ties at least four questions to an animation state', () => {
    expect(questions21.filter((question) => question.kind === 'diagram').length).toBeGreaterThanOrEqual(4)
  })

  it('does not treat the old DDL as a 2026 deadline', () => {
    const question = questions21.find((item) => item.id === 'l21-q6')
    expect(question?.examTag).toBe('了解')
    expect(
      checkAnswer(question!, {
        kind: 'truefalse',
        value: false,
        correction: '那些日期是课件原文里的旧学期记录，不是 2026 年截止日期',
      }).correct,
    ).toBe(true)
  })

  it('accepts the RTP one-sentence definition', () => {
    const question = questions21.find((item) => item.id === 'l21-q1')
    expect(checkAnswer(question!, { kind: 'term', value: '多媒体数据传输协议' }).correct).toBe(true)
    expect(checkAnswer(question!, { kind: 'term', value: '一种加密协议' }).correct).toBe(false)
  })
})
