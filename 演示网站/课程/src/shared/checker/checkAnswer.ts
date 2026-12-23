import {
  matchesAccepted,
  sameText,
  trimAnswer,
  uniqueSorted,
  withinTolerance,
} from './normalize'
import type {
  CalcQuestion,
  CheckResult,
  DiagramQuestion,
  MultipleQuestion,
  OrderQuestion,
  Question,
  ShortQuestion,
  SingleQuestion,
  Submission,
  TextQuestion,
  TrueFalseQuestion,
} from './types'

function baseResult(question: Question, partial: Partial<CheckResult> & Pick<CheckResult, 'correct' | 'score' | 'maxScore'>): CheckResult {
  return {
    details: [],
    missed: [],
    extra: [],
    explanation: question.explanation,
    source: question.source,
    needsSelfCheck: false,
    points: [],
    ...partial,
  }
}

function failKind(question: Question): CheckResult {
  return baseResult(question, {
    correct: false,
    score: 0,
    maxScore: 1,
    details: ['提交的题型与题目不一致。'],
  })
}

function checkSingle(question: SingleQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'single') return failKind(question)
  const correct = submission.value === question.answer
  return baseResult(question, {
    correct,
    score: correct ? 1 : 0,
    maxScore: 1,
    details: [correct ? '选项正确。' : '选项与标准答案不一致。'],
  })
}

function checkMultiple(question: MultipleQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'multiple') return failKind(question)
  const expected = uniqueSorted(question.answer)
  const actual = uniqueSorted(submission.value)
  const missed = expected.filter((id) => !actual.includes(id))
  const extra = actual.filter((id) => !expected.includes(id))
  const correct = missed.length === 0 && extra.length === 0
  const details = [correct ? '多选集合完全一致。' : '多选集合与标准答案不一致。']
  if (missed.length > 0) details.push(`漏选：${missed.join('、')}`)
  if (extra.length > 0) details.push(`错选：${extra.join('、')}`)
  return baseResult(question, {
    correct,
    score: correct ? 1 : 0,
    maxScore: 1,
    details,
    missed,
    extra,
  })
}

function checkTrueFalse(question: TrueFalseQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'truefalse') return failKind(question)
  if (submission.value !== question.answer) {
    return baseResult(question, {
      correct: false,
      score: 0,
      maxScore: 1,
      details: ['判断结果与标准答案不一致。'],
    })
  }
  if (!question.answer) {
    const corrections = question.acceptedCorrections ?? []
    if (corrections.length === 0) {
      return baseResult(question, {
        correct: true,
        score: 1,
        maxScore: 1,
        details: ['判断正确。'],
      })
    }
    const rewritten = matchesAccepted(submission.correction ?? '', corrections)
    return baseResult(question, {
      correct: rewritten,
      score: rewritten ? 1 : 0,
      maxScore: 1,
      details: [rewritten ? '判断正确，改写与可接受答案一致。' : '判断为错，但改写未匹配可接受答案。'],
    })
  }
  return baseResult(question, {
    correct: true,
    score: 1,
    maxScore: 1,
    details: ['判断正确。'],
  })
}

function checkText(question: TextQuestion, submission: Submission): CheckResult {
  if (submission.kind !== question.kind) return failKind(question)
  const correct = matchesAccepted(submission.value, question.accepted)
  return baseResult(question, {
    correct,
    score: correct ? 1 : 0,
    maxScore: 1,
    details: [correct ? '文本与可接受答案之一一致。' : '去掉首尾空白后，未匹配任何可接受答案。'],
  })
}

function checkCalc(question: CalcQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'calc') return failKind(question)
  const details: string[] = []
  const valueOk = withinTolerance(submission.value, question.answer, question.tolerance)
  details.push(valueOk ? '最终数值在允许误差内。' : '最终数值超出允许误差。')

  let unitOk = true
  if (question.unit) {
    unitOk = sameText(submission.unit ?? '', question.unit)
    details.push(unitOk ? '单位正确。' : `单位应为 ${question.unit}。`)
  }

  let intermediatesOk = true
  for (const item of question.intermediates ?? []) {
    const actual = submission.intermediates?.[item.key]
    const ok = actual !== undefined && withinTolerance(actual, item.value, item.tolerance)
    if (!ok) intermediatesOk = false
    details.push(ok ? `${item.label} 正确。` : `${item.label} 不正确或未填写。`)
  }

  const correct = valueOk && unitOk && intermediatesOk
  return baseResult(question, {
    correct,
    score: correct ? 1 : 0,
    maxScore: 1,
    details,
  })
}

function checkOrder(question: OrderQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'order') return failKind(question)
  const correct =
    submission.value.length === question.answer.length &&
    submission.value.every((id, index) => id === question.answer[index])
  return baseResult(question, {
    correct,
    score: correct ? 1 : 0,
    maxScore: 1,
    details: [correct ? '步骤顺序完全一致。' : '步骤顺序与标准序列不一致。'],
  })
}

function pointHit(text: string, keywordGroups: string[][]): boolean {
  const haystack = trimAnswer(text)
  return keywordGroups.every((group) => group.some((keyword) => haystack.includes(trimAnswer(keyword))))
}

function checkShort(question: ShortQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'short') return failKind(question)
  const points = question.points.map((point) => ({
    id: point.id,
    label: point.label,
    hit: pointHit(submission.value, point.keywordGroups),
  }))
  const score = points.filter((point) => point.hit).length
  const maxScore = Math.max(1, points.length)
  const allHit = points.length > 0 && score === points.length

  if (!question.autoGrade) {
    return baseResult(question, {
      correct: false,
      score,
      maxScore,
      details: ['请对照要点自查'],
      needsSelfCheck: true,
      points,
      reference: question.reference,
    })
  }

  return baseResult(question, {
    correct: allHit,
    score,
    maxScore,
    details: [allHit ? '评分要点均已命中。' : '部分评分要点未命中，请对照标准要点。'],
    points,
    reference: question.reference,
  })
}

function checkDiagram(question: DiagramQuestion, submission: Submission): CheckResult {
  if (submission.kind !== 'diagram') return failKind(question)
  if (submission.stateId !== question.boundState) {
    return baseResult(question, {
      correct: false,
      score: 0,
      maxScore: 1,
      details: ['当前演示状态与题目绑定的状态不一致。请先把演示操作到题目指定的状态。'],
    })
  }
  const inner = checkAnswer(question.inner, submission.inner)
  return {
    ...inner,
    explanation: question.explanation,
    source: question.source,
    details: ['演示状态匹配。', ...inner.details],
  }
}

export function checkAnswer(question: Question, submission: Submission): CheckResult {
  switch (question.kind) {
    case 'single':
      return checkSingle(question, submission)
    case 'multiple':
      return checkMultiple(question, submission)
    case 'truefalse':
      return checkTrueFalse(question, submission)
    case 'fill':
    case 'term':
      return checkText(question, submission)
    case 'calc':
      return checkCalc(question, submission)
    case 'order':
      return checkOrder(question, submission)
    case 'short':
      return checkShort(question, submission)
    case 'diagram':
      return checkDiagram(question, submission)
  }
}
