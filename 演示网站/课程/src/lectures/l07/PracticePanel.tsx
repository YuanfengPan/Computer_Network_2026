import { useMemo, useState } from 'react'
import {
  Alert,
  Button,
  Checkbox,
  Input,
  InputNumber,
  Radio,
  Result,
  Space,
  Tag,
  Typography,
} from 'antd'
import {
  checkAnswer,
  saveQuestionProgress,
  type CheckResult,
  type Question,
  type Submission,
} from '../../shared'

const { Paragraph, Text, Title } = Typography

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

function stateFor(boundState: string, demuxState: string, checksumState: string): string {
  if (boundState.startsWith('l07-ck') || boundState.startsWith('l07-udpck')) return checksumState
  return demuxState
}

function QuestionCard({
  question,
  index,
  currentState,
}: {
  question: Question
  index: number
  currentState: string
}) {
  const inner = question.kind === 'diagram' ? question.inner : question
  const [single, setSingle] = useState<string>()
  const [multiple, setMultiple] = useState<string[]>([])
  const [tf, setTf] = useState<boolean>()
  const [correction, setCorrection] = useState('')
  const [text, setText] = useState('')
  const [calc, setCalc] = useState<number | null>(null)
  const [unit, setUnit] = useState('')
  const [intermediates, setIntermediates] = useState<Record<string, number | null>>({})
  const [order, setOrder] = useState<string[]>([])
  const [short, setShort] = useState('')
  const [result, setResult] = useState<CheckResult | null>(null)

  const remaining = useMemo(() => {
    if (inner.kind !== 'order') return []
    return inner.steps.filter((step) => !order.includes(step.id))
  }, [inner, order])

  function buildInner(): Submission | null {
    if (inner.kind === 'single') {
      return single ? { kind: 'single', value: single } : null
    }
    if (inner.kind === 'multiple') {
      return multiple.length > 0 ? { kind: 'multiple', value: multiple } : null
    }
    if (inner.kind === 'truefalse') {
      return tf === undefined ? null : { kind: 'truefalse', value: tf, correction }
    }
    if (inner.kind === 'fill' || inner.kind === 'term') {
      return text.trim() ? { kind: inner.kind, value: text } : null
    }
    if (inner.kind === 'calc') {
      if (calc === null) return null
      const values: Record<string, number> = {}
      for (const item of inner.intermediates ?? []) {
        const value = intermediates[item.key]
        if (value === null || value === undefined) return null
        values[item.key] = value
      }
      return { kind: 'calc', value: calc, unit: inner.unit ? unit : undefined, intermediates: values }
    }
    if (inner.kind === 'order') {
      return order.length === inner.steps.length ? { kind: 'order', value: order } : null
    }
    if (inner.kind === 'short') {
      return short.trim() ? { kind: 'short', value: short } : null
    }
    return null
  }

  function submit() {
    const built = buildInner()
    if (!built) return
    const submission: Submission =
      question.kind === 'diagram' ? { kind: 'diagram', stateId: currentState, inner: built } : built
    const checked = checkAnswer(question, submission)
    setResult(checked)
    saveQuestionProgress(question, checked)
  }

  return (
    <article className="l07-question" data-question-id={question.id}>
      <Space wrap>
        <Text strong>
          {index + 1}. {kindLabel(question.kind)}
        </Text>
        {question.examTag ? <Tag>{question.examTag}</Tag> : null}
      </Space>
      <Paragraph style={{ marginTop: 8 }}>{question.stem}</Paragraph>
      {question.kind === 'diagram' ? (
        <Alert
          type={currentState === question.boundState ? 'success' : 'info'}
          showIcon
          title={
            currentState === question.boundState
              ? '演示已停在本题要求的状态，可以提交。'
              : '请先操作上方演示，再提交本题。状态不一致时，判题会提示先把演示做到指定状态。'
          }
          style={{ marginBottom: 12 }}
        />
      ) : null}

      {inner.kind === 'single' ? (
        <Radio.Group value={single} onChange={(event) => setSingle(event.target.value)}>
          <Space orientation="vertical">
            {inner.options.map((option) => (
              <Radio key={option.id} value={option.id}>
                {option.id}. {option.text}
              </Radio>
            ))}
          </Space>
        </Radio.Group>
      ) : null}

      {inner.kind === 'multiple' ? (
        <Checkbox.Group value={multiple} onChange={(value) => setMultiple(value as string[])}>
          <Space orientation="vertical">
            {inner.options.map((option) => (
              <Checkbox key={option.id} value={option.id}>
                {option.id}. {option.text}
              </Checkbox>
            ))}
          </Space>
        </Checkbox.Group>
      ) : null}

      {inner.kind === 'truefalse' ? (
        <Space orientation="vertical" style={{ width: '100%' }}>
          <Radio.Group value={tf} onChange={(event) => setTf(event.target.value)}>
            <Radio value={true}>正确</Radio>
            <Radio value={false}>错误</Radio>
          </Radio.Group>
          {tf === false ? (
            <Input.TextArea
              rows={2}
              value={correction}
              onChange={(event) => setCorrection(event.target.value)}
              placeholder="若判断为错误，请写出改正后的说法"
            />
          ) : null}
        </Space>
      ) : null}

      {inner.kind === 'fill' || inner.kind === 'term' ? (
        <Input.TextArea
          rows={inner.kind === 'term' ? 3 : 2}
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="提交前不会显示答案"
        />
      ) : null}

      {inner.kind === 'calc' ? (
        <Space orientation="vertical">
          {(inner.intermediates ?? []).map((item) => (
            <label key={item.key}>
              {item.label}{' '}
              <InputNumber
                value={intermediates[item.key] ?? null}
                onChange={(value) =>
                  setIntermediates((prev) => ({ ...prev, [item.key]: typeof value === 'number' ? value : null }))
                }
              />
            </label>
          ))}
          <label>
            最终结果{' '}
            <InputNumber value={calc} onChange={(value) => setCalc(typeof value === 'number' ? value : null)} />
          </label>
          {inner.unit ? (
            <label>
              单位 <Input value={unit} onChange={(event) => setUnit(event.target.value)} style={{ width: 120 }} />
            </label>
          ) : null}
        </Space>
      ) : null}

      {inner.kind === 'order' ? (
        <div className="l07-order-list">
          <Text>已选顺序：{order.length === 0 ? '尚未选择' : order.map((id) => inner.steps.find((step) => step.id === id)?.text).join(' → ')}</Text>
          {remaining.map((step) => (
            <Button key={step.id} onClick={() => setOrder((prev) => [...prev, step.id])}>
              下一步选：{step.text}
            </Button>
          ))}
          {order.length > 0 ? (
            <Button onClick={() => setOrder((prev) => prev.slice(0, -1))}>撤销上一步</Button>
          ) : null}
        </div>
      ) : null}

      {inner.kind === 'short' ? (
        <Input.TextArea
          rows={4}
          value={short}
          onChange={(event) => setShort(event.target.value)}
          placeholder="按要点作答。提交前不显示参考答案。"
        />
      ) : null}

      <div style={{ marginTop: 12 }}>
        <Button type="primary" onClick={submit}>
          提交本题
        </Button>
      </div>

      {result ? (
        <Result
          status={result.needsSelfCheck ? 'info' : result.correct ? 'success' : 'error'}
          title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '正确' : '不正确'}
          subTitle={result.details.join(' ')}
          extra={
            <Space orientation="vertical" style={{ width: '100%', textAlign: 'left' }}>
              <Paragraph>解析：{result.explanation}</Paragraph>
              <Paragraph>
                出处：{result.source.file}
                {result.source.pages ? `，${result.source.pages}` : ''}
              </Paragraph>
              {result.points.length > 0 ? (
                <Paragraph>
                  要点：
                  {result.points.map((point) => `${point.label}${point.hit ? '（命中）' : '（未命中）'}`).join('；')}
                </Paragraph>
              ) : null}
              {result.reference ? <Paragraph>参考答案：{result.reference}</Paragraph> : null}
            </Space>
          }
        />
      ) : null}
    </article>
  )
}

export function PracticePanel({
  title,
  questions,
  demuxState,
  checksumState,
}: {
  title: string
  questions: Question[]
  demuxState: string
  checksumState: string
}) {
  return (
    <section className="l07-practice" aria-label={title}>
      <Title level={3}>{title}</Title>
      <Paragraph>共 {questions.length} 题。提交后显示对错、解析和课件出处。未提交前不给出答案。</Paragraph>
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        {questions.map((question, index) => (
          <QuestionCard
            key={question.id}
            question={question}
            index={index}
            currentState={
              question.kind === 'diagram'
                ? stateFor(question.boundState, demuxState, checksumState)
                : demuxState
            }
          />
        ))}
      </Space>
    </section>
  )
}
