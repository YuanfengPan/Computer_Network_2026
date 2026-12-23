import { useMemo, useState } from 'react'
import {
  Alert,
  Button,
  Checkbox,
  Form,
  Input,
  InputNumber,
  Progress,
  Radio,
  Result,
  Space,
  Steps,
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
  switch (kind) {
    case 'single':
      return '单选'
    case 'multiple':
      return '多选'
    case 'truefalse':
      return '判断并改错'
    case 'fill':
      return '填空'
    case 'term':
      return '名词解释'
    case 'calc':
      return '计算'
    case 'order':
      return '排序'
    case 'short':
      return '简答'
    case 'diagram':
      return '读图'
  }
}

function emptySubmission(question: Question): Submission {
  switch (question.kind) {
    case 'single':
      return { kind: 'single', value: '' }
    case 'multiple':
      return { kind: 'multiple', value: [] }
    case 'truefalse':
      return { kind: 'truefalse', value: true }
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
      return {
        kind: 'diagram',
        stateId: '',
        inner: emptySubmission(question.inner),
      }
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
      <Space orientation="vertical" style={{ width: '100%' }}>
        <Alert
          type="info"
          showIcon
          title={`本题绑定演示状态：${question.boundState}`}
          description="请先操作上方演示，再提交。状态不一致时判题器会要求先把演示做到指定状态。"
        />
        <QuestionForm
          question={question.inner}
          submission={inner}
          disabled={disabled}
          onChange={(next) => onChange({ kind: 'diagram', stateId: '', inner: next })}
        />
      </Space>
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

  if (question.kind === 'multiple' && submission.kind === 'multiple') {
    return (
      <Checkbox.Group
        disabled={disabled}
        value={submission.value}
        onChange={(value) => onChange({ kind: 'multiple', value: value as string[] })}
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
        placeholder={question.kind === 'term' ? '用一句话写出核心意思' : '填写答案'}
        onChange={(event) => onChange({ kind: question.kind, value: event.target.value })}
      />
    )
  }

  if (question.kind === 'calc' && submission.kind === 'calc') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {(question.intermediates ?? []).map((item) => (
          <label key={item.key}>
            <Text>{item.label}</Text>
            <InputNumber
              disabled={disabled}
              style={{ width: '100%', marginTop: 4 }}
              value={submission.intermediates?.[item.key]}
              onChange={(value) =>
                onChange({
                  ...submission,
                  intermediates: {
                    ...submission.intermediates,
                    [item.key]: typeof value === 'number' ? value : Number.NaN,
                  },
                })
              }
            />
          </label>
        ))}
        <label>
          <Text>最终结果{question.unit ? `（${question.unit}）` : ''}</Text>
          <InputNumber
            disabled={disabled}
            style={{ width: '100%', marginTop: 4 }}
            value={Number.isFinite(submission.value) ? submission.value : undefined}
            onChange={(value) =>
              onChange({
                ...submission,
                value: typeof value === 'number' ? value : Number.NaN,
              })
            }
          />
        </label>
      </Space>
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
          const step = question.steps.find((item) => item.id === id)
          return (
            <div key={id} style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
              <Text style={{ flex: 1 }}>
                {index + 1}. {step?.text ?? id}
              </Text>
              <Button disabled={disabled || index === 0} onClick={() => move(index, -1)}>
                上移
              </Button>
              <Button
                disabled={disabled || index === submission.value.length - 1}
                onClick={() => move(index, 1)}
              >
                下移
              </Button>
            </div>
          )
        })}
      </Space>
    )
  }

  if (question.kind === 'short' && submission.kind === 'short') {
    return (
      <Input.TextArea
        disabled={disabled}
        rows={4}
        value={submission.value}
        onChange={(event) => onChange({ kind: 'short', value: event.target.value })}
      />
    )
  }

  return null
}

function ResultView({ result }: { result: CheckResult }) {
  return (
    <Result
      status={
        result.details.some((line) => line.includes('状态不一致')) || result.needsSelfCheck
          ? 'info'
          : result.correct
            ? 'success'
            : 'error'
      }
      title={
        result.details.some((line) => line.includes('状态不一致'))
          ? '请先把演示操作到题目指定的状态'
          : result.needsSelfCheck
            ? '请对照要点自查'
            : result.correct
              ? '回答正确'
              : '回答有误'
      }
      subTitle={
        result.details.some((line) => line.includes('状态不一致'))
          ? '演示状态还不匹配，本题尚未判分'
          : `得分 ${result.score} / ${result.maxScore}`
      }
      extra={
        <Space orientation="vertical" style={{ width: '100%', textAlign: 'left' }}>
          {result.details.map((line) => (
            <Text key={line}>{line}</Text>
          ))}
          {result.points.length > 0
            ? result.points.map((point) => (
                <Text key={point.id}>
                  {point.hit ? '命中' : '未命中'}：{point.label}
                </Text>
              ))
            : null}
          {result.details.some((line) => line.includes('状态不一致')) ? null : (
            <>
              {result.reference ? (
                <Paragraph>
                  <Text strong>参考答案：</Text>
                  {result.reference}
                </Paragraph>
              ) : null}
              <Paragraph>
                <Text strong>解析：</Text>
                {result.explanation}
              </Paragraph>
              <Text type="secondary">
                出处：{result.source.file}
                {result.source.pages ? `，${result.source.pages}` : ''}
              </Text>
            </>
          )}
        </Space>
      }
    />
  )
}

export function PracticePanel({
  questions,
  demoState,
}: {
  questions: Question[]
  demoState: string
}) {
  const [index, setIndex] = useState(0)
  const [drafts, setDrafts] = useState<Record<string, Submission>>({})
  const [results, setResults] = useState<Record<string, CheckResult>>({})
  const question = questions[index]
  const submission = drafts[question.id] ?? emptySubmission(question)
  const result = results[question.id]
  const stateMismatch = Boolean(result?.details.some((line) => line.includes('状态不一致')))
  const answered = Object.values(results).filter(
    (item) => !item.details.some((line) => line.includes('状态不一致')),
  ).length

  const boundState = question.kind === 'diagram' ? question.boundState : demoState

  const submit = () => {
    const payload: Submission =
      question.kind === 'diagram' && submission.kind === 'diagram'
        ? { ...submission, stateId: demoState }
        : submission
    const checked = checkAnswer(question, payload)
    const mismatch = checked.details.some((line) => line.includes('状态不一致'))
    if (!mismatch) saveQuestionProgress(question, checked)
    setResults((prev) => ({ ...prev, [question.id]: checked }))
  }

  const stepItems = useMemo(
    () =>
      questions.map((item, itemIndex) => ({
        title: ' ',
        status: results[item.id]
          ? results[item.id].correct || results[item.id].needsSelfCheck
            ? ('finish' as const)
            : ('error' as const)
          : itemIndex === index
            ? ('process' as const)
            : ('wait' as const),
      })),
    [index, questions, results],
  )

  return (
    <section className="l05-practice" aria-label="本讲练习">
      <style>{`
        @media (max-width: 767px) {
          .l05-practice .ant-steps { display: none; }
        }
      `}</style>
      <Title level={3}>本讲练习</Title>
      <Paragraph>
        共 {questions.length} 题。提交前不显示答案。读图题要先把演示做到题目写明的状态。当前演示状态：
        <Text code>{demoState}</Text>
      </Paragraph>
      <Progress percent={Math.round((answered / questions.length) * 100)} />
      <Steps size="small" current={index} items={stepItems} style={{ margin: '16px 0' }} />
      <Space wrap style={{ marginBottom: 12 }}>
        <Tag>{kindLabel(question.kind)}</Tag>
        {question.examTag === '了解' ? <Tag color="gold">了解，非考试重点</Tag> : <Tag color="blue">考试向</Tag>}
      </Space>
      <Paragraph strong>
        {index + 1}. {question.stem}
      </Paragraph>
      {question.kind === 'diagram' ? (
        <Paragraph type="secondary">需要状态 {boundState}</Paragraph>
      ) : null}
      <Form layout="vertical">
        <QuestionForm
          question={question}
          submission={submission}
          disabled={Boolean(result) && !stateMismatch}
          onChange={(next) => setDrafts((prev) => ({ ...prev, [question.id]: next }))}
        />
      </Form>
      <Space wrap style={{ marginTop: 16 }}>
        <Button type="primary" onClick={submit} disabled={Boolean(result) && !stateMismatch}>
          提交本题
        </Button>
        <Button disabled={index === 0} onClick={() => setIndex((value) => value - 1)}>
          上一题
        </Button>
        <Button
          disabled={index === questions.length - 1}
          onClick={() => setIndex((value) => value + 1)}
        >
          下一题
        </Button>
      </Space>
      {result ? <ResultView result={result} /> : null}
    </section>
  )
}
