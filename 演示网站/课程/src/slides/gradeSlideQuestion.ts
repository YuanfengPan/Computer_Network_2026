import type { SlideQuestion } from './types'

function uniqueSorted(ids: string[]): string[] {
  return [...new Set(ids)].sort()
}

/** Exact-set grading for 不定项: missed or extra options are both wrong. */
export function gradeSlideQuestion(question: SlideQuestion, selected: string[]): boolean {
  const expected = uniqueSorted(question.answers)
  const actual = uniqueSorted(selected)
  return expected.length === actual.length && expected.every((id, index) => id === actual[index])
}

export function formatAnswerSet(question: SlideQuestion): string {
  return uniqueSorted(question.answers)
    .map((id) => {
      const option = question.options.find((item) => item.id === id)
      return option ? `${id}. ${option.text}` : id
    })
    .join('；')
}
