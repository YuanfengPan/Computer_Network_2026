export type QuestionKind =
  | 'single'
  | 'multiple'
  | 'truefalse'
  | 'fill'
  | 'term'
  | 'calc'
  | 'order'
  | 'short'
  | 'diagram'

export interface CoursewareSource {
  file: string
  pages?: string
}

export interface ChoiceOption {
  id: string
  text: string
}

interface QuestionBase {
  id: string
  lectureId: string
  stem: string
  explanation: string
  source: CoursewareSource
  examTag?: '重点' | '了解'
}

export interface SingleQuestion extends QuestionBase {
  kind: 'single'
  options: ChoiceOption[]
  answer: string
}

export interface MultipleQuestion extends QuestionBase {
  kind: 'multiple'
  options: ChoiceOption[]
  answer: string[]
}

export interface TrueFalseQuestion extends QuestionBase {
  kind: 'truefalse'
  answer: boolean
  acceptedCorrections?: string[]
}

export interface TextQuestion extends QuestionBase {
  kind: 'fill' | 'term'
  accepted: string[]
}

export interface CalcIntermediate {
  key: string
  label: string
  value: number
  tolerance: number
}

export interface CalcQuestion extends QuestionBase {
  kind: 'calc'
  answer: number
  tolerance: number
  unit?: string
  intermediates?: CalcIntermediate[]
}

export interface OrderQuestion extends QuestionBase {
  kind: 'order'
  steps: ChoiceOption[]
  answer: string[]
}

export interface ShortPoint {
  id: string
  label: string
  keywordGroups: string[][]
}

export interface ShortQuestion extends QuestionBase {
  kind: 'short'
  points: ShortPoint[]
  reference: string
  autoGrade: boolean
}

export interface DiagramQuestion extends QuestionBase {
  kind: 'diagram'
  boundState: string
  inner: Exclude<Question, DiagramQuestion>
}

export type Question =
  | SingleQuestion
  | MultipleQuestion
  | TrueFalseQuestion
  | TextQuestion
  | CalcQuestion
  | OrderQuestion
  | ShortQuestion
  | DiagramQuestion

export type Submission =
  | { kind: 'single'; value: string }
  | { kind: 'multiple'; value: string[] }
  | { kind: 'truefalse'; value: boolean; correction?: string }
  | { kind: 'fill' | 'term'; value: string }
  | { kind: 'calc'; value: number; unit?: string; intermediates?: Record<string, number> }
  | { kind: 'order'; value: string[] }
  | { kind: 'short'; value: string }
  | { kind: 'diagram'; stateId: string; inner: Submission }

export interface PointHit {
  id: string
  label: string
  hit: boolean
}

export interface CheckResult {
  correct: boolean
  score: number
  maxScore: number
  details: string[]
  missed: string[]
  extra: string[]
  explanation: string
  source: CoursewareSource
  needsSelfCheck: boolean
  points: PointHit[]
  reference?: string
}

export interface StoredQuestionProgress {
  questionId: string
  lectureId: string
  correct: boolean
  needsSelfCheck: boolean
  submittedAt: string
}
