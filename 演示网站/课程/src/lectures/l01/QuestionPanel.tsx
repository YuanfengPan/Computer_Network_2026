import { useMemo, useState } from 'react'
import {
  Alert,
  Button,
  Checkbox,
  Input,
  InputNumber,
  Radio,
  Space,
  Tag,
  Typography,
} from 'antd'
import {
  saveQuestionProgress,
  type CheckResult,
  type Question,
  type Submission,
} from '../../shared/checker'
import { checkLecture01Answer } from './questions'

const { Paragraph, Text } = Typography

function emptySubmission(question: Question): Submission {
  switch (question.kind) {
    case 'single':
      return { kind: 'single', value: '' }
    case 'multiple':
      return { kind: 'multiple', value: [] }
    case 'truefalse':
      return { kind: 'truefalse', value: true, correction: '' }
    case 'fill':
    case 'term':
      return { kind: question.kind, value: '' }
    case 'calc':
      return { kind: 'calc', value: Number.NaN, unit: question.unit, intermediates: {} }
    case 'order':
      return { kind: 'order', value: question.steps.map((step) => step.id) }
    case 'short':
      return { kind: 'short', value: '' }
    case 'diagram':
      return { kind: 'diagram', stateId: '', inner: emptySubmission(question.inner) }
  }
}

function moveItem(list: string[], index: number, delta: number): string[] {
  const next = [...list]
  const target = index + delta
  if (target < 0 || target >= next.length) return next
  const [item] = next.splice(index, 1)
  next.splice(target, 0, item)
  return next
}

function AnswerFields({
  question,
  value,
  onChange,
}: {
  question: Question
  value: Submission
  onChange: (next: Submission) => void
}) {
  if (question.kind === 'diagram') {
    if (value.kind !== 'diagram') return null
    return <AnswerFields question={question.inner} value={value.inner} onChange={(inner) => onChange({ ...value, inner })} />
  }

  if (question.kind === 'single' && value.kind === 'single') {
    return (
      <Radio.Group
        value={value.value || undefined}
        onChange={(event) => onChange({ kind: 'single', value: event.target.value })}
        style={{ display: 'flex', flexDirection: 'column', gap: 8 }}
      >
        {question.options.map((option) => (
          <Radio key={option.id} value={option.id}>
            {option.id}. {option.text}
          </Radio>
        ))}
      </Radio.Group>
    )
  }

  if (question.kind === 'multiple' && value.kind === 'multiple') {
    return (
      <Checkbox.Group
        value={value.value}
        onChange={(checked) => onChange({ kind: 'multiple', value: checked.map(String) })}
        style={{ display: 'flex', flexDirection: 'column', gap: 8 }}
      >
        {question.options.map((option) => (
          <Checkbox key={option.id} value={option.id}>
            {option.id}. {option.text}
          </Checkbox>
        ))}
      </Checkbox.Group>
    )
  }

  if (question.kind === 'truefalse' && value.kind === 'truefalse') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        <Radio.Group
          value={value.value}
          onChange={(event) => onChange({ ...value, value: event.target.value })}
        >
          <Radio value={true}>正确</Radio>
          <Radio value={false}>错误</Radio>
        </Radio.Group>
        {!value.value ? (
          <Input.TextArea
            rows={2}
            placeholder="若判断为错误，请写出改正后的说法"
            value={value.correction}
            onChange={(event) => onChange({ ...value, correction: event.target.value })}
          />
        ) : null}
      </Space>
    )
  }

  if ((question.kind === 'fill' || question.kind === 'term') && (value.kind === 'fill' || value.kind === 'term')) {
    return (
      <Input.TextArea
        rows={question.kind === 'term' ? 3 : 2}
        value={value.value}
        onChange={(event) => onChange({ kind: question.kind, value: event.target.value })}
      />
    )
  }

  if (question.kind === 'calc' && value.kind === 'calc') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {(question.intermediates ?? []).map((item) => (
          <label key={item.key}>
            <Text>{item.label}</Text>
            <InputNumber
              style={{ width: '100%', marginTop: 4 }}
              value={value.intermediates?.[item.key]}
              onChange={(next) =>
                onChange({
                  ...value,
                  intermediates: { ...value.intermediates, [item.key]: Number(next) },
                })
              }
            />
          </label>
        ))}
        <label>
          <Text>最终数值{question.unit ? `（单位：${question.unit}）` : ''}</Text>
          <InputNumber
            style={{ width: '100%', marginTop: 4 }}
            value={Number.isFinite(value.value) ? value.value : undefined}
            onChange={(next) => onChange({ ...value, value: Number(next) })}
          />
        </label>
      </Space>
    )
  }

  if (question.kind === 'order' && value.kind === 'order') {
    const labels = new Map(question.steps.map((step) => [step.id, step.text]))
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {value.value.map((id, index) => (
          <div key={id} style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Text>
              {index + 1}. {labels.get(id)}
            </Text>
            <Button size="small" onClick={() => onChange({ kind: 'order', value: moveItem(value.value, index, -1) })}>
              上移
            </Button>
            <Button size="small" onClick={() => onChange({ kind: 'order', value: moveItem(value.value, index, 1) })}>
              下移
            </Button>
          </div>
        ))}
      </Space>
    )
  }

  if (question.kind === 'short' && value.kind === 'short') {
    return (
      <Input.TextArea
        rows={4}
        value={value.value}
        onChange={(event) => onChange({ kind: 'short', value: event.target.value })}
      />
    )
  }

  return null
}

export function QuestionPanel({
  questions,
  resolveStateId,
  stateHint,
}: {
  questions: Question[]
  resolveStateId: (boundState: string) => string
  stateHint: string
}) {
  const [drafts, setDrafts] = useState<Record<string, Submission>>(() =>
    Object.fromEntries(questions.map((question) => [question.id, emptySubmission(question)])),
  )
  const [results, setResults] = useState<Record<string, CheckResult>>({})

  const answered = useMemo(() => Object.keys(results).length, [results])

  function submit(question: Question) {
    const draft = drafts[question.id] ?? emptySubmission(question)
    const submission =
      question.kind === 'diagram' && draft.kind === 'diagram'
        ? { ...draft, stateId: resolveStateId(question.boundState) }
        : draft
    const result = checkLecture01Answer(question, submission)
    saveQuestionProgress(question, result)
    setResults((prev) => ({ ...prev, [question.id]: result }))
  }

  return (
    <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
      <Alert
        type="info"
        showIcon
        title="本讲练习"
        description={`共 ${questions.length} 题。提交前不显示答案。读图题会核对本页演示的当前状态。${stateHint} 已提交 ${answered} 题。`}
      />
      {questions.map((question, index) => {
        const result = results[question.id]
        return (
          <section
            key={question.id}
            id={question.id}
            style={{ background: '#fff', border: '1px solid #f0f0f0', borderRadius: 8, padding: 16 }}
          >
            <Space wrap style={{ marginBottom: 8 }}>
              <Text strong>
                第 {index + 1} 题
              </Text>
              <Tag>{question.kind === 'diagram' ? '读图' : question.kind}</Tag>
              {question.examTag ? <Tag color={question.examTag === '重点' ? 'blue' : 'default'}>{question.examTag}</Tag> : null}
            </Space>
            <Paragraph>{question.stem}</Paragraph>
            {question.kind === 'diagram' ? (
              <Paragraph type="secondary">本题绑定状态 {question.boundState}。请先把演示操作到该状态再提交。</Paragraph>
            ) : null}
            <AnswerFields
              question={question}
              value={drafts[question.id] ?? emptySubmission(question)}
              onChange={(next) => setDrafts((prev) => ({ ...prev, [question.id]: next }))}
            />
            <Button type="primary" style={{ marginTop: 12 }} onClick={() => submit(question)}>
              提交本题
            </Button>
            {result ? (
              <Alert
                style={{ marginTop: 12 }}
                type={result.needsSelfCheck ? 'warning' : result.correct ? 'success' : 'error'}
                showIcon
                title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '回答正确' : '回答有误'}
                description={
                  <div>
                    {result.details.map((line) => (
                      <div key={line}>{line}</div>
                    ))}
                    <div>解析：{result.explanation}</div>
                    <div>
                      出处：{result.source.file}
                      {result.source.pages ? `，${result.source.pages}` : ''}
                    </div>
                    {result.points.length > 0 ? (
                      <div>
                        要点：
                        {result.points.map((point) => (
                          <div key={point.id}>
                            {point.hit ? '已命中' : '未命中'} — {point.label}
                          </div>
                        ))}
                      </div>
                    ) : null}
                    {result.reference ? <div>参考答案：{result.reference}</div> : null}
                  </div>
                }
              />
            ) : null}
          </section>
        )
      })}
    </Space>
  )
}
