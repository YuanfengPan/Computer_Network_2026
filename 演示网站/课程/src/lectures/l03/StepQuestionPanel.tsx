import { useState } from 'react'
import { Alert, Button, Form, Input, Radio, Space, Tag, Typography } from 'antd'
import { checkAnswer, type CheckResult, type Question, type Submission } from '../../shared'
import type { HttpStep } from './steps'

const { Paragraph, Text, Title } = Typography

function emptySubmission(question: Question): Submission {
  switch (question.kind) {
    case 'single':
      return { kind: 'single', value: '' }
    case 'truefalse':
      return { kind: 'truefalse', value: true }
    case 'fill':
    case 'term':
      return { kind: question.kind, value: '' }
    case 'order':
      return { kind: 'order', value: question.steps.map((step) => step.id) }
    case 'diagram':
      return { kind: 'diagram', stateId: '', inner: emptySubmission(question.inner) }
    default:
      return { kind: 'fill', value: '' }
  }
}

function QuestionForm({
  question,
  submission,
  onChange,
  disabled,
}: {
  question: Question
  submission: Submission
  onChange: (next: Submission) => void
  disabled: boolean
}) {
  if (question.kind === 'diagram') {
    const inner = submission.kind === 'diagram' ? submission.inner : emptySubmission(question.inner)
    return (
      <QuestionForm
        question={question.inner}
        submission={inner}
        disabled={disabled}
        onChange={(next) => onChange({ kind: 'diagram', stateId: '', inner: next })}
      />
    )
  }
  if (question.kind === 'single' && submission.kind === 'single') {
    return (
      <Radio.Group
        disabled={disabled}
        value={submission.value}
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
  if (question.kind === 'truefalse' && submission.kind === 'truefalse') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        <Radio.Group
          disabled={disabled}
          value={submission.value}
          onChange={(event) =>
            onChange({ kind: 'truefalse', value: event.target.value, correction: submission.correction })
          }
        >
          <Radio value={true}>正确</Radio>
          <Radio value={false}>错误</Radio>
        </Radio.Group>
        {!submission.value ? (
          <Input.TextArea
            disabled={disabled}
            rows={2}
            placeholder="判断为错误时，请改写正确说法"
            value={submission.correction ?? ''}
            onChange={(event) =>
              onChange({ kind: 'truefalse', value: false, correction: event.target.value })
            }
          />
        ) : null}
      </Space>
    )
  }
  if ((question.kind === 'fill' || question.kind === 'term') && submission.kind === question.kind) {
    return (
      <Input
        disabled={disabled}
        value={submission.value}
        placeholder="填写答案"
        onChange={(event) => onChange({ kind: question.kind, value: event.target.value })}
      />
    )
  }
  if (question.kind === 'order' && submission.kind === 'order') {
    const move = (index: number, delta: number) => {
      const next = [...submission.value]
      const target = index + delta
      if (target < 0 || target >= next.length) return
      const current = next[index]
      next[index] = next[target]
      next[target] = current
      onChange({ kind: 'order', value: next })
    }
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {submission.value.map((id, index) => {
          const item = question.steps.find((step) => step.id === id)
          return (
            <div key={id} style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
              <Text style={{ flex: 1 }}>
                {index + 1}. {item?.text ?? id}
              </Text>
              <Button disabled={disabled || index === 0} onClick={() => move(index, -1)}>
                上移
              </Button>
              <Button disabled={disabled || index === submission.value.length - 1} onClick={() => move(index, 1)}>
                下移
              </Button>
            </div>
          )
        })}
      </Space>
    )
  }
  return null
}

export function StepQuestionPanel({
  step,
  currentStepId,
  demoState,
}: {
  step: HttpStep
  currentStepId: string
  demoState: string
}) {
  const question = step.question
  const [submission, setSubmission] = useState<Submission>(() => emptySubmission(question))
  const [result, setResult] = useState<CheckResult | null>(null)
  const [stepMismatch, setStepMismatch] = useState(false)

  const submit = () => {
    if (currentStepId !== step.id) {
      setStepMismatch(true)
      setResult(null)
      return
    }
    const payload: Submission =
      question.kind === 'diagram' && submission.kind === 'diagram'
        ? { ...submission, stateId: demoState }
        : submission
    const checked = checkAnswer(question, payload)
    const mismatch = checked.details.some((line) => line.includes('状态不一致'))
    setStepMismatch(mismatch)
    setResult(mismatch ? null : checked)
  }

  return (
    <section aria-label="当前步骤题">
      <Title level={5} style={{ marginTop: 0 }}>
        当前步骤题
      </Title>
      <Space wrap style={{ marginBottom: 8 }}>
        <Tag>步骤 {step.id}</Tag>
        <Tag>第 {step.slide.page} 页</Tag>
      </Space>
      <Paragraph strong>{question.stem}</Paragraph>
      <Form layout="vertical">
        <QuestionForm
          question={question}
          submission={submission}
          disabled={Boolean(result)}
          onChange={setSubmission}
        />
      </Form>
      <Button type="primary" onClick={submit} disabled={Boolean(result)} style={{ marginTop: 12 }}>
        提交本题
      </Button>
      {stepMismatch ? (
        <Alert
          style={{ marginTop: 12 }}
          type="warning"
          showIcon
          title="步骤不一致，本题尚未判分"
          description="时钟已经不在提交时的那一步。请先回到该步，再提交。"
        />
      ) : null}
      {result ? (
        <Alert
          style={{ marginTop: 12 }}
          type={result.correct || result.needsSelfCheck ? 'success' : 'error'}
          showIcon
          title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '回答正确' : '回答有误'}
          description={
            <Space orientation="vertical">
              {result.details.map((line) => (
                <Text key={line}>{line}</Text>
              ))}
              <Text>解析：{result.explanation}</Text>
              <Text type="secondary">
                出处：{result.source.file}
                {result.source.pages ? `，${result.source.pages}` : ''}
              </Text>
            </Space>
          }
        />
      ) : (
        <Paragraph type="secondary" style={{ marginTop: 8 }}>
          提交前不显示答案。
        </Paragraph>
      )}
    </section>
  )
}
