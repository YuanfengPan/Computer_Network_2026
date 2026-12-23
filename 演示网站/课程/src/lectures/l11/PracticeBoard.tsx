import { useMemo, useState } from 'react'
import {
  Alert,
  Button,
  Checkbox,
  Input,
  InputNumber,
  Progress,
  Radio,
  Result,
  Space,
  Tag,
  Typography,
} from 'antd'
import { checkAnswer, saveQuestionProgress, type CheckResult, type Question, type Submission } from '../../shared'

const { Paragraph, Text, Title } = Typography

interface PracticeBoardProps {
  questions: Question[]
  diagramDemo: Record<string, string>
  demoStates: Record<string, string>
}

function picked<K extends Submission['kind']>(submission: Submission | undefined, kind: K) {
  if (!submission || submission.kind !== kind) return undefined
  return submission as Extract<Submission, { kind: K }>
}

function kindLabel(kind: Question['kind']): string {
  const labels: Record<Question['kind'], string> = {
    single: '单选',
    multiple: '多选',
    truefalse: '判断并改错',
    fill: '填空',
    term: '名词解释',
    calc: '计算',
    order: '排序',
    short: '简答',
    diagram: '读图',
  }
  return labels[kind]
}

export function PracticeBoard({ questions, diagramDemo, demoStates }: PracticeBoardProps) {
  const [answers, setAnswers] = useState<Record<string, Submission | undefined>>({})
  const [results, setResults] = useState<Record<string, CheckResult>>({})
  const [orders, setOrders] = useState<Record<string, string[]>>({})

  const done = Object.keys(results).length
  const correct = Object.values(results).filter((item) => item.correct).length

  const initialOrders = useMemo(() => {
    const map: Record<string, string[]> = {}
    for (const question of questions) {
      if (question.kind === 'order') map[question.id] = question.steps.map((step) => step.id)
    }
    return map
  }, [questions])

  function move(questionId: string, index: number, delta: number) {
    setOrders((prev) => {
      const current = [...(prev[questionId] ?? initialOrders[questionId] ?? [])]
      const next = index + delta
      if (next < 0 || next >= current.length) return prev
      const swap = current[index]
      current[index] = current[next]
      current[next] = swap
      return { ...prev, [questionId]: current }
    })
  }

  function submit(question: Question) {
    let submission = answers[question.id]
    if (question.kind === 'order') {
      submission = { kind: 'order', value: orders[question.id] ?? initialOrders[question.id] ?? [] }
    }
    if (question.kind === 'diagram') {
      const demo = diagramDemo[question.id]
      const stateId = demo ? demoStates[demo] ?? '' : ''
      const inner = answers[question.id]
      if (!inner || inner.kind === 'diagram') return
      submission = { kind: 'diagram', stateId, inner }
    }
    if (!submission) return
    const result = checkAnswer(question, submission)
    setResults((prev) => ({ ...prev, [question.id]: result }))
    saveQuestionProgress(question, result)
  }

  return (
    <section className="lecture-panel">
      <Title level={3}>本讲练习</Title>
      <Paragraph>共 {questions.length} 题。提交前不显示答案。读图题要先把对应演示操作到题目指定状态。</Paragraph>
      <Progress percent={Math.round((done / questions.length) * 100)} format={() => `${done}/${questions.length}`} />
      <Paragraph type="secondary">已核对 {done} 题，其中正确 {correct} 题。</Paragraph>
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        {questions.map((question, index) => {
          const result = results[question.id]
          const order = orders[question.id] ?? initialOrders[question.id] ?? []
          return (
            <article key={question.id} className="practice-card">
              <Space wrap>
                <Text strong>
                  {index + 1}. {kindLabel(question.kind)}
                </Text>
                {question.examTag ? <Tag color={question.examTag === '了解' ? 'default' : 'blue'}>{question.examTag === '了解' ? '了解，非考试重点' : '考试重点'}</Tag> : null}
              </Space>
              <Paragraph style={{ marginTop: 8 }}>{question.stem}</Paragraph>
              {question.kind === 'single' ? (
                <Radio.Group
                  className="practice-options"
                  value={picked(answers[question.id], 'single')?.value}
                  onChange={(event) =>
                    setAnswers((prev) => ({ ...prev, [question.id]: { kind: 'single', value: event.target.value } }))
                  }
                >
                  {question.options.map((option) => (
                    <Radio key={option.id} value={option.id}>
                      {option.id}. {option.text}
                    </Radio>
                  ))}
                </Radio.Group>
              ) : null}
              {question.kind === 'multiple' ? (
                <Checkbox.Group
                  className="practice-options"
                  value={picked(answers[question.id], 'multiple')?.value ?? []}
                  onChange={(value) =>
                    setAnswers((prev) => ({ ...prev, [question.id]: { kind: 'multiple', value: value as string[] } }))
                  }
                >
                  {question.options.map((option) => (
                    <Checkbox key={option.id} value={option.id}>
                      {option.id}. {option.text}
                    </Checkbox>
                  ))}
                </Checkbox.Group>
              ) : null}
              {question.kind === 'truefalse' ? (
                <Space orientation="vertical" style={{ width: '100%' }}>
                  <Radio.Group
                    value={picked(answers[question.id], 'truefalse')?.value}
                    onChange={(event) =>
                      setAnswers((prev) => ({
                        ...prev,
                        [question.id]: {
                          kind: 'truefalse',
                          value: event.target.value as boolean,
                          correction: picked(prev[question.id], 'truefalse')?.correction ?? '',
                        },
                      }))
                    }
                  >
                    <Radio value={true}>正确</Radio>
                    <Radio value={false}>错误</Radio>
                  </Radio.Group>
                  <Input.TextArea
                    placeholder="若判断为错误，请写出改正"
                    value={picked(answers[question.id], 'truefalse')?.correction ?? ''}
                    onChange={(event) =>
                      setAnswers((prev) => ({
                        ...prev,
                        [question.id]: {
                          kind: 'truefalse',
                          value: picked(prev[question.id], 'truefalse')?.value ?? false,
                          correction: event.target.value,
                        },
                      }))
                    }
                  />
                </Space>
              ) : null}
              {question.kind === 'fill' || question.kind === 'term' ? (
                <Input
                  value={
                    answers[question.id]?.kind === 'fill' || answers[question.id]?.kind === 'term'
                      ? (answers[question.id] as { kind: 'fill' | 'term'; value: string }).value
                      : ''
                  }
                  onChange={(event) =>
                    setAnswers((prev) => ({ ...prev, [question.id]: { kind: question.kind, value: event.target.value } }))
                  }
                />
              ) : null}
              {question.kind === 'calc' ? (
                <Space wrap>
                  {(question.intermediates ?? []).map((item) => (
                    <label key={item.key}>
                      {item.label}
                      <InputNumber
                        style={{ marginLeft: 8 }}
                        onChange={(value) =>
                          setAnswers((prev) => {
                            const current = prev[question.id]
                            const intermediates = current?.kind === 'calc' ? { ...current.intermediates } : {}
                            intermediates[item.key] = Number(value)
                            return {
                              ...prev,
                              [question.id]: {
                                kind: 'calc',
                                value: current?.kind === 'calc' ? current.value : Number.NaN,
                                unit: question.unit,
                                intermediates,
                              },
                            }
                          })
                        }
                      />
                    </label>
                  ))}
                  <label>
                    最终结果{question.unit ? `（${question.unit}）` : ''}
                    <InputNumber
                      style={{ marginLeft: 8 }}
                      onChange={(value) =>
                        setAnswers((prev) => {
                          const current = prev[question.id]
                          return {
                            ...prev,
                            [question.id]: {
                              kind: 'calc',
                              value: Number(value),
                              unit: question.unit,
                              intermediates: current?.kind === 'calc' ? current.intermediates : {},
                            },
                          }
                        })
                      }
                    />
                  </label>
                </Space>
              ) : null}
              {question.kind === 'order' ? (
                <div>
                  {order.map((id, stepIndex) => {
                    const step = question.steps.find((item) => item.id === id)
                    return (
                      <div key={id} className="order-row">
                        <span>
                          {stepIndex + 1}. {step?.text}
                        </span>
                        <Button onClick={() => move(question.id, stepIndex, -1)}>上移</Button>
                        <Button onClick={() => move(question.id, stepIndex, 1)}>下移</Button>
                      </div>
                    )
                  })}
                </div>
              ) : null}
              {question.kind === 'short' ? (
                <Input.TextArea
                  rows={4}
                  value={picked(answers[question.id], 'short')?.value ?? ''}
                  onChange={(event) =>
                    setAnswers((prev) => ({ ...prev, [question.id]: { kind: 'short', value: event.target.value } }))
                  }
                />
              ) : null}
              {question.kind === 'diagram' ? (
                <Space orientation="vertical" style={{ width: '100%' }}>
                  <Alert
                    type="info"
                    showIcon
                    title={`当前演示状态：${demoStates[diagramDemo[question.id] ?? ''] || '尚未记录'}。题目绑定状态：${question.boundState}。`}
                  />
                  {question.inner.kind === 'fill' ? (
                    <Input
                      placeholder="根据当前动画作答"
                      value={answers[question.id]?.kind === 'fill' ? (answers[question.id] as { kind: 'fill'; value: string }).value : ''}
                      onChange={(event) =>
                        setAnswers((prev) => ({ ...prev, [question.id]: { kind: 'fill', value: event.target.value } }))
                      }
                    />
                  ) : null}
                  {question.inner.kind === 'calc' ? (
                    <InputNumber
                      placeholder="数值"
                      onChange={(value) =>
                        setAnswers((prev) => ({
                          ...prev,
                          [question.id]: { kind: 'calc', value: Number(value), unit: question.inner.kind === 'calc' ? question.inner.unit : undefined },
                        }))
                      }
                    />
                  ) : null}
                  {question.inner.kind === 'single' ? (
                    <Radio.Group
                      className="practice-options"
                      value={picked(answers[question.id], 'single')?.value}
                      onChange={(event) =>
                        setAnswers((prev) => ({ ...prev, [question.id]: { kind: 'single', value: event.target.value } }))
                      }
                    >
                      {question.inner.options.map((option) => (
                        <Radio key={option.id} value={option.id}>
                          {option.id}. {option.text}
                        </Radio>
                      ))}
                    </Radio.Group>
                  ) : null}
                </Space>
              ) : null}
              <div style={{ marginTop: 12 }}>
                <Button type="primary" onClick={() => submit(question)}>
                  提交
                </Button>
              </div>
              {result ? (
                <Result
                  status={result.needsSelfCheck ? 'info' : result.correct ? 'success' : 'error'}
                  title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '正确' : '不正确'}
                  subTitle={result.details.join(' ')}
                >
                  <Paragraph>{result.explanation}</Paragraph>
                  <Paragraph type="secondary">
                    出处：{result.source.file}
                    {result.source.pages ? `，页 ${result.source.pages}` : ''}
                  </Paragraph>
                  {result.reference ? <Paragraph>参考答案：{result.reference}</Paragraph> : null}
                  {result.points.length > 0 ? (
                    <ul>
                      {result.points.map((point) => (
                        <li key={point.id}>
                          {point.hit ? '已覆盖' : '未覆盖'}：{point.label}
                        </li>
                      ))}
                    </ul>
                  ) : null}
                </Result>
              ) : null}
            </article>
          )
        })}
      </Space>
    </section>
  )
}
