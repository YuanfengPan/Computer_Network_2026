import { describe, expect, it } from 'vitest'
import { formatAnswerSet, gradeSlideQuestion } from './gradeSlideQuestion'
import type { SlideQuestion } from './types'

const question: SlideQuestion = {
  page: 2,
  stem: '关于「课程信息」，下列哪些安排与本页一致？',
  options: [
    { id: 'A', text: '教室：理教302' },
    { id: 'B', text: '答疑：邮件或微信提前预约' },
    { id: 'C', text: '本课不设答疑' },
    { id: 'D', text: '上课地点改在图书馆' },
  ],
  answers: ['A', 'B'],
  explanation: '本页写有教室理教302，并要求答疑提前预约。',
  quote: '答疑：邮件或微信提前预约',
}

describe('gradeSlideQuestion', () => {
  it('accepts the exact correct set regardless of selection order', () => {
    expect(gradeSlideQuestion(question, ['B', 'A'])).toBe(true)
  })

  it('rejects a subset, a superset, and an empty selection', () => {
    expect(gradeSlideQuestion(question, ['A'])).toBe(false)
    expect(gradeSlideQuestion(question, ['A', 'B', 'C'])).toBe(false)
    expect(gradeSlideQuestion(question, [])).toBe(false)
  })

  it('allows a single correct option when that is the whole answer set', () => {
    const single: SlideQuestion = { ...question, answers: ['B'] }
    expect(gradeSlideQuestion(single, ['B'])).toBe(true)
    expect(gradeSlideQuestion(single, ['A', 'B'])).toBe(false)
  })

  it('formats the correct set for display after submit', () => {
    expect(formatAnswerSet(question)).toContain('A. 教室：理教302')
    expect(formatAnswerSet(question)).toContain('B. 答疑：邮件或微信提前预约')
  })
})
