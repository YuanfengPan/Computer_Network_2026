import { useMemo, useState } from 'react'
import { Alert, Button, Checkbox, Input, InputNumber, Radio, Space, Tag, Typography } from 'antd'
import { checkAnswer, saveQuestionProgress } from '../../shared/checker'
import type { CheckResult, Question, Submission } from '../../shared/checker'

const { Paragraph, Text, Title } = Typography

function kindLabel(question: Question): string {
  if (question.kind === 'diagram') return '读图'
  const labels: Record<Question['kind'], string> = {
    single: '单选',
    multiple: '多选',
    truefalse: '判断',
    fill: '填空',
    term: '名词解释',
    calc: '计算',
    order: '排序',
    short: '简答',
    diagram: '读图',
  }
  return labels[question.kind]
}

function QuestionCard({
  question,
  index,
  demoState,
}: {
  question: Question
  index: number
  demoState: string
}) {
  const inner = question.kind === 'diagram' ? question.inner : question
  const [single, setSingle] = useState<string>()
  const [multiple, setMultiple] = useState<string[]>([])
  const [truth, setTruth] = useState<boolean>()
  const [correction, setCorrection] = useState('')
  const [text, setText] = useState('')
  const [calc, setCalc] = useState<number | null>(null)
  const [unit, setUnit] = useState('')
  const [intermediates, setIntermediates] = useState<Record<string, number | null>>({})
  const [order, setOrder] = useState<string[]>(inner.kind === 'order' ? [...inner.steps].reverse().map((step) => step.id) : [])
  const [result, setResult] = useState<CheckResult | null>(null)

  const submission = useMemo<Submission | null>(() => {
    if (inner.kind === 'single') return single ? { kind: 'single', value: single } : null
    if (inner.kind === 'multiple') return { kind: 'multiple', value: multiple }
    if (inner.kind === 'truefalse') return truth === undefined ? null : { kind: 'truefalse', value: truth, correction }
    if (inner.kind === 'fill' || inner.kind === 'term') return { kind: inner.kind, value: text }
    if (inner.kind === 'calc') {
      if (calc === null) return null
      const values: Record<string, number> = {}
      for (const item of inner.intermediates ?? []) {
        const current = intermediates[item.key]
        if (current === null || current === undefined) return null
        values[item.key] = current
      }
      return { kind: 'calc', value: calc, unit: inner.unit ? unit : undefined, intermediates: values }
    }
    if (inner.kind === 'order') return { kind: 'order', value: order }
    if (inner.kind === 'short') return { kind: 'short', value: text }
    return null
  }, [calc, correction, inner, intermediates, multiple, order, single, text, truth, unit])

  function move(stepId: string, direction: -1 | 1) {
    setOrder((current) => {
      const indexOf = current.indexOf(stepId)
      const nextIndex = indexOf + direction
      if (indexOf < 0 || nextIndex < 0 || nextIndex >= current.length) return current
      const copy = [...current]
      const [item] = copy.splice(indexOf, 1)
      copy.splice(nextIndex, 0, item)
      return copy
    })
  }

  function submit() {
    if (!submission) return
    const payload: Submission = question.kind === 'diagram' ? { kind: 'diagram', stateId: demoState, inner: submission } : submission
    const checked = checkAnswer(question, payload)
    saveQuestionProgress(question, checked)
    setResult(checked)
  }

  return (
    <article className="lecture-question" data-question={question.id}>
      <Space wrap size="small">
        <Text strong>
          {index + 1}. {kindLabel(question)}
        </Text>
        {question.examTag === '了解' ? <Tag>了解，非考试重点</Tag> : null}
        {question.examTag === '重点' ? <Tag color="blue">考试重点</Tag> : null}
      </Space>
      <Paragraph style={{ marginTop: 8 }}>{question.stem}</Paragraph>
      {question.kind === 'diagram' ? (
        <Alert
          type="info"
          showIcon
          title={`本题绑定演示状态 ${question.boundState}。请先把上方演示操作到该状态再提交。当前状态：${demoState}`}
        />
      ) : null}

      {inner.kind === 'single' ? (
        <Radio.Group className="lecture-options" value={single} onChange={(event) => setSingle(event.target.value)}>
          {inner.options.map((option) => (
            <Radio key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Radio>
          ))}
        </Radio.Group>
      ) : null}

      {inner.kind === 'multiple' ? (
        <Checkbox.Group className="lecture-options" value={multiple} onChange={(value) => setMultiple(value as string[])}>
          {inner.options.map((option) => (
            <Checkbox key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Checkbox>
          ))}
        </Checkbox.Group>
      ) : null}

      {inner.kind === 'truefalse' ? (
        <div className="lecture-options">
          <Radio.Group value={truth} onChange={(event) => setTruth(event.target.value)}>
            <Radio value={true}>正确</Radio>
            <Radio value={false}>错误</Radio>
          </Radio.Group>
          {truth === false ? (
            <Input.TextArea
              rows={2}
              value={correction}
              onChange={(event) => setCorrection(event.target.value)}
              placeholder="若判断为错误，请写出改正后的说法"
            />
          ) : null}
        </div>
      ) : null}

      {inner.kind === 'fill' || inner.kind === 'term' || inner.kind === 'short' ? (
        <Input.TextArea rows={inner.kind === 'short' ? 4 : 2} value={text} onChange={(event) => setText(event.target.value)} />
      ) : null}

      {inner.kind === 'calc' ? (
        <Space orientation="vertical" style={{ width: '100%', margin: '8px 0 12px' }}>
          {(inner.intermediates ?? []).map((item) => (
            <label key={item.key}>
              {item.label}{' '}
              <InputNumber
                value={intermediates[item.key] ?? null}
                onChange={(value) => setIntermediates((current) => ({ ...current, [item.key]: value }))}
              />
            </label>
          ))}
          <label>
            最终结果 {inner.unit ? `（${inner.unit}）` : ''}{' '}
            <InputNumber value={calc} onChange={(value) => setCalc(value)} />
          </label>
          {inner.unit ? <Input value={unit} onChange={(event) => setUnit(event.target.value)} placeholder="单位" style={{ maxWidth: 160 }} /> : null}
        </Space>
      ) : null}

      {inner.kind === 'order' ? (
        <div className="lecture-order">
          {order.map((stepId, stepIndex) => {
            const step = inner.steps.find((item) => item.id === stepId)
            return (
              <div className="lecture-order-row" key={stepId}>
                <Text>
                  {stepIndex + 1}. {step?.text}
                </Text>
                <Button size="small" onClick={() => move(stepId, -1)} disabled={stepIndex === 0}>
                  上移
                </Button>
                <Button size="small" onClick={() => move(stepId, 1)} disabled={stepIndex === order.length - 1}>
                  下移
                </Button>
              </div>
            )
          })}
        </div>
      ) : null}

      <Button type="primary" onClick={submit} disabled={!submission}>
        提交本题
      </Button>

      {result ? (
        <div className="lecture-result">
          <Alert
            type={result.needsSelfCheck ? 'warning' : result.correct ? 'success' : 'error'}
            showIcon
            title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '回答正确' : '回答有误'}
            description={
              <div>
                <p>{result.details.join(' ')}</p>
                <p>{result.explanation}</p>
                <p>
                  出处：{result.source.file}
                  {result.source.pages ? `，${result.source.pages}` : ''}
                </p>
                {result.points.length > 0 ? (
                  <ul>
                    {result.points.map((point) => (
                      <li key={point.id}>
                        {point.hit ? '已覆盖' : '未覆盖'}：{point.label}
                      </li>
                    ))}
                  </ul>
                ) : null}
                {result.reference ? <p>参考答案：{result.reference}</p> : null}
              </div>
            }
          />
        </div>
      ) : null}
    </article>
  )
}

export function PracticePanel({ questions, demoState }: { questions: Question[]; demoState: string }) {
  return (
    <section className="lecture-practice" aria-label="本讲练习">
      <Title level={3} style={{ marginTop: 0 }}>
        本讲练习
      </Title>
      <Paragraph>共 {questions.length} 题。提交前不显示答案。读图题要先把演示停在题目指定的状态。</Paragraph>
      {questions.map((question, index) => (
        <QuestionCard key={question.id} question={question} index={index} demoState={demoState} />
      ))}
    </section>
  )
}
