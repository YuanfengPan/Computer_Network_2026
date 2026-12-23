import { describe, expect, it } from 'vitest'
import { checkAnswer } from './checkAnswer'
import type {
  CalcQuestion,
  DiagramQuestion,
  MultipleQuestion,
  OrderQuestion,
  ShortQuestion,
  SingleQuestion,
  TextQuestion,
  TrueFalseQuestion,
} from './types'

const source = { file: '课程资料/01-课件/第一讲_(2) 网络基础知识.pptx', pages: '示意页' }

const single: SingleQuestion = {
  id: 'q-single',
  lectureId: '02',
  kind: 'single',
  stem: '示例单选',
  explanation: '解析',
  source,
  options: [
    { id: 'A', text: '甲' },
    { id: 'B', text: '乙' },
  ],
  answer: 'B',
}

const multiple: MultipleQuestion = {
  id: 'q-multi',
  lectureId: '02',
  kind: 'multiple',
  stem: '示例多选',
  explanation: '解析',
  source,
  options: [
    { id: 'A', text: '甲' },
    { id: 'B', text: '乙' },
    { id: 'C', text: '丙' },
  ],
  answer: ['A', 'C'],
}

const truefalse: TrueFalseQuestion = {
  id: 'q-tf',
  lectureId: '02',
  kind: 'truefalse',
  stem: '示例判断',
  explanation: '解析',
  source,
  answer: false,
  acceptedCorrections: ['分组交换', 'packet switching'],
}

const fill: TextQuestion = {
  id: 'q-fill',
  lectureId: '08',
  kind: 'fill',
  stem: '示例填空',
  explanation: '解析',
  source,
  accepted: ['回退 N', 'GBN'],
}

const calc: CalcQuestion = {
  id: 'q-calc',
  lectureId: '02',
  kind: 'calc',
  stem: '示例计算',
  explanation: '解析',
  source,
  answer: 12.5,
  tolerance: 0.05,
  unit: 'ms',
  intermediates: [{ key: 'tx', label: '传输时延', value: 10, tolerance: 0 }],
}

const order: OrderQuestion = {
  id: 'q-order',
  lectureId: '09',
  kind: 'order',
  stem: '示例排序',
  explanation: '解析',
  source,
  steps: [
    { id: 'syn', text: 'SYN' },
    { id: 'synack', text: 'SYN+ACK' },
    { id: 'ack', text: 'ACK' },
  ],
  answer: ['syn', 'synack', 'ack'],
}

const short: ShortQuestion = {
  id: 'q-short',
  lectureId: '09',
  kind: 'short',
  stem: '示例简答',
  explanation: '解析',
  source,
  autoGrade: true,
  reference: '参考答案',
  points: [
    { id: 'p1', label: '旧 SYN', keywordGroups: [['旧', '延迟'], ['SYN']] },
    { id: 'p2', label: '第三次握手', keywordGroups: [['第三次'], ['确认', 'ACK']] },
  ],
}

const openShort: ShortQuestion = {
  ...short,
  id: 'q-open',
  autoGrade: false,
}

const diagram: DiagramQuestion = {
  id: 'q-diagram',
  lectureId: '08',
  kind: 'diagram',
  stem: '示例读图',
  explanation: '读图解析',
  source,
  boundState: 'gbn-pkt2-lost',
  inner: single,
}

describe('checkAnswer', () => {
  it('checks single choice exactly', () => {
    expect(checkAnswer(single, { kind: 'single', value: 'B' }).correct).toBe(true)
    expect(checkAnswer(single, { kind: 'single', value: 'A' }).correct).toBe(false)
  })

  it('requires the full multiple-choice set and reports miss/extra', () => {
    const ok = checkAnswer(multiple, { kind: 'multiple', value: ['C', 'A'] })
    expect(ok.correct).toBe(true)
    const bad = checkAnswer(multiple, { kind: 'multiple', value: ['A', 'B'] })
    expect(bad.correct).toBe(false)
    expect(bad.missed).toEqual(['C'])
    expect(bad.extra).toEqual(['B'])
  })

  it('requires a rewrite when the statement is false', () => {
    expect(
      checkAnswer(truefalse, { kind: 'truefalse', value: false, correction: ' 分组交换 ' }).correct,
    ).toBe(true)
    expect(checkAnswer(truefalse, { kind: 'truefalse', value: false, correction: '电路交换' }).correct).toBe(
      false,
    )
    expect(checkAnswer(truefalse, { kind: 'truefalse', value: true }).correct).toBe(false)
  })

  it('matches fill-in answers after trimming', () => {
    expect(checkAnswer(fill, { kind: 'fill', value: '  GBN ' }).correct).toBe(true)
    expect(checkAnswer(fill, { kind: 'fill', value: '回退N' }).correct).toBe(false)
  })

  it('checks calculation value, unit, and intermediates', () => {
    expect(
      checkAnswer(calc, {
        kind: 'calc',
        value: 12.52,
        unit: 'ms',
        intermediates: { tx: 10 },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(calc, {
        kind: 'calc',
        value: 13,
        unit: 'ms',
        intermediates: { tx: 10 },
      }).correct,
    ).toBe(false)
  })

  it('requires the exact step order', () => {
    expect(checkAnswer(order, { kind: 'order', value: ['syn', 'synack', 'ack'] }).correct).toBe(true)
    expect(checkAnswer(order, { kind: 'order', value: ['syn', 'ack', 'synack'] }).correct).toBe(false)
  })

  it('scores short answers by keyword points', () => {
    const hit = checkAnswer(short, {
      kind: 'short',
      value: '延迟的旧 SYN 会让双方误建连接，因此需要第三次确认。',
    })
    expect(hit.correct).toBe(true)
    expect(hit.score).toBe(2)
  })

  it('marks open short answers for self-check and still returns a reference', () => {
    const result = checkAnswer(openShort, { kind: 'short', value: '我按自己的话写。' })
    expect(result.needsSelfCheck).toBe(true)
    expect(result.details).toContain('请对照要点自查')
    expect(result.reference).toBe('参考答案')
  })

  it('binds diagram questions to a demo state', () => {
    expect(
      checkAnswer(diagram, {
        kind: 'diagram',
        stateId: 'gbn-pkt2-lost',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(true)
    expect(
      checkAnswer(diagram, {
        kind: 'diagram',
        stateId: 'start',
        inner: { kind: 'single', value: 'B' },
      }).correct,
    ).toBe(false)
  })
})
