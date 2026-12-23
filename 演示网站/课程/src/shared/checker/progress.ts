import type { CheckResult, Question, StoredQuestionProgress } from './types'

const PROGRESS_KEY = 'cn2026-course-question-progress'

function readAll(): Record<string, StoredQuestionProgress> {
  try {
    const raw = localStorage.getItem(PROGRESS_KEY)
    if (!raw) return {}
    return JSON.parse(raw) as Record<string, StoredQuestionProgress>
  } catch {
    return {}
  }
}

function writeAll(data: Record<string, StoredQuestionProgress>) {
  try {
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(data))
  } catch {
    // 本地存储不可用时，判题结果仍当场显示。
  }
}

export function saveQuestionProgress(question: Question, result: CheckResult) {
  const all = readAll()
  all[question.id] = {
    questionId: question.id,
    lectureId: question.lectureId,
    correct: result.correct,
    needsSelfCheck: result.needsSelfCheck,
    submittedAt: new Date().toISOString(),
  }
  writeAll(all)
}

export function readQuestionProgress(): StoredQuestionProgress[] {
  return Object.values(readAll())
}

export function readWrongQuestions(): StoredQuestionProgress[] {
  return readQuestionProgress().filter((item) => !item.correct && !item.needsSelfCheck)
}
