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
      return { kind: 'truefalse', value: true, correction: '' }
    case 'fill':
      return { kind: 'fill', value: '' }
    case 'term':
      return { kind: 'term', value: '' }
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

function moveItem(ids: string[], index: number, direction: -1 | 1): string[] {
  const next = [...ids]
  const target = index + direction
  if (target < 0 || target >= next.length) return next
  const current = next[index]
  const swap = next[target]
  if (current === undefined || swap === undefined) return next
  next[index] = swap
  next[target] = current
  return next
}

function QuestionFields({
  question,
  value,
  onChange,
}: {
  question: Question
  value: Submission
  onChange: (next: Submission) => void
}) {
  if (question.kind === 'diagram') {
    const innerValue = value.kind === 'diagram' ? value.inner : emptySubmission(question.inner)
    return (
      <QuestionFields
        question={question.inner}
        value={innerValue}
        onChange={(inner) =>
          onChange({
            kind: 'diagram',
            stateId: value.kind === 'diagram' ? value.stateId : '',
            inner,
          })
        }
      />
    )
  }

  if (question.kind === 'single' && value.kind === 'single') {
    return (
      <Radio.Group value={value.value} onChange={(event) => onChange({ kind: 'single', value: event.target.value })}>
        <Space orientation="vertical">
          {question.options.map((option) => (
            <Radio key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Radio>
          ))}
        </Space>
      </Radio.Group>
    )
  }

  if (question.kind === 'multiple' && value.kind === 'multiple') {
    return (
      <Checkbox.Group
        value={value.value}
        onChange={(checked) => onChange({ kind: 'multiple', value: checked.map(String) })}
      >
        <Space orientation="vertical">
          {question.options.map((option) => (
            <Checkbox key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Checkbox>
          ))}
        </Space>
      </Checkbox.Group>
    )
  }

  if (question.kind === 'truefalse' && value.kind === 'truefalse') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        <Radio.Group
          value={value.value}
          onChange={(event) => onChange({ ...value, value: event.target.value as boolean })}
        >
          <Radio value={true}>正确</Radio>
          <Radio value={false}>错误</Radio>
        </Radio.Group>
        {value.value === false ? (
          <Input.TextArea
            rows={2}
            value={value.correction}
            placeholder="若判断为错误，请写出改正后的说法"
            onChange={(event) => onChange({ ...value, correction: event.target.value })}
          />
        ) : null}
      </Space>
    )
  }

  if ((question.kind === 'fill' || question.kind === 'term') && (value.kind === 'fill' || value.kind === 'term')) {
    return (
      <Input
        value={value.value}
        placeholder={question.kind === 'term' ? '用一句话写出核心意思' : '填写答案'}
        onChange={(event) => onChange({ kind: question.kind, value: event.target.value })}
      />
    )
  }

  if (question.kind === 'calc' && value.kind === 'calc') {
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {(question.intermediates ?? []).map((item) => (
          <Space key={item.key} wrap>
            <Text>{item.label}</Text>
            <InputNumber
              value={value.intermediates?.[item.key]}
              onChange={(next) =>
                onChange({
                  ...value,
                  intermediates: { ...value.intermediates, [item.key]: typeof next === 'number' ? next : Number.NaN },
                })
              }
            />
          </Space>
        ))}
        <Space wrap>
          <Text>最终结果</Text>
          <InputNumber
            value={Number.isFinite(value.value) ? value.value : undefined}
            onChange={(next) => onChange({ ...value, value: typeof next === 'number' ? next : Number.NaN })}
          />
          {question.unit ? <Text>{question.unit}</Text> : null}
        </Space>
      </Space>
    )
  }

  if (question.kind === 'order' && value.kind === 'order') {
    const labels = new Map(question.steps.map((step) => [step.id, step.text]))
    return (
      <Space orientation="vertical" style={{ width: '100%' }}>
        {value.value.map((id, index) => (
          <Space key={id} wrap>
            <Text>
              {index + 1}. {labels.get(id) ?? id}
            </Text>
            <Button size="small" onClick={() => onChange({ kind: 'order', value: moveItem(value.value, index, -1) })}>
              上移
            </Button>
            <Button size="small" onClick={() => onChange({ kind: 'order', value: moveItem(value.value, index, 1) })}>
              下移
            </Button>
          </Space>
        ))}
      </Space>
    )
  }

  if (question.kind === 'short' && value.kind === 'short') {
    return (
      <Input.TextArea
        rows={4}
        value={value.value}
        placeholder="写出要点"
        onChange={(event) => onChange({ kind: 'short', value: event.target.value })}
      />
    )
  }

  return null
}

export function Practice({
  questions,
  demoState,
  demoHint,
}: {
  questions: Question[]
  demoState: string
  demoHint: string
}) {
  const [index, setIndex] = useState(0)
  const [drafts, setDrafts] = useState<Record<string, Submission>>({})
  const [results, setResults] = useState<Record<string, CheckResult>>({})
  const question = questions[index]
  const submittedCount = Object.keys(results).length
  const correctCount = Object.values(results).filter((item) => item.correct).length

  const draft = useMemo(() => {
    if (!question) return null
    return drafts[question.id] ?? emptySubmission(question)
  }, [drafts, question])

  if (!question || !draft) return null

  const result = results[question.id]

  const submit = () => {
    let submission = draft
    if (question.kind === 'diagram' && submission.kind === 'diagram') {
      submission = { ...submission, stateId: demoState }
    }
    const checked = checkAnswer(question, submission)
    saveQuestionProgress(question, checked)
    setResults((current) => ({ ...current, [question.id]: checked }))
  }

  return (
    <section>
      <Title level={3}>本讲练习</Title>
      <Paragraph>
        共 {questions.length} 题。提交前不显示答案。读图题会核对当前演示状态：{demoHint}
      </Paragraph>
      <Paragraph>
        当前演示状态：<Text code>{demoState}</Text>
      </Paragraph>
      <Progress percent={Math.round((submittedCount / questions.length) * 100)} format={() => `${submittedCount}/${questions.length}`} />
      <Steps
        size="small"
        current={index}
        onChange={setIndex}
        style={{ margin: '16px 0' }}
        items={questions.map((item, itemIndex) => ({
          title: `${itemIndex + 1}`,
          status: results[item.id] ? (results[item.id]?.correct ? 'finish' : 'error') : itemIndex === index ? 'process' : 'wait',
        }))}
      />
      <Space wrap style={{ marginBottom: 8 }}>
        <Tag>{kindLabel(question.kind)}</Tag>
        {question.examTag ? <Tag color={question.examTag === '了解' ? 'default' : 'blue'}>{question.examTag === '了解' ? '了解，非考试重点' : '考试重点'}</Tag> : null}
      </Space>
      <Paragraph strong>{question.stem}</Paragraph>
      {question.kind === 'diagram' ? (
        <Alert
          type="info"
          showIcon
          style={{ marginBottom: 12 }}
          title="请先把上方演示操作到题目要求的状态，再提交。状态不符时本题不计为正确。"
        />
      ) : null}
      <Form layout="vertical" onFinish={submit}>
        <QuestionFields
          question={question}
          value={draft}
          onChange={(next) => setDrafts((current) => ({ ...current, [question.id]: next }))}
        />
        <Space wrap style={{ marginTop: 12 }}>
          <Button type="primary" htmlType="submit">
            提交本题
          </Button>
          <Button disabled={index === 0} onClick={() => setIndex((current) => current - 1)}>
            上一题
          </Button>
          <Button disabled={index === questions.length - 1} onClick={() => setIndex((current) => current + 1)}>
            下一题
          </Button>
        </Space>
      </Form>
      {result ? (
        <Result
          style={{ padding: '16px 0' }}
          status={result.needsSelfCheck ? 'info' : result.correct ? 'success' : 'error'}
          title={result.needsSelfCheck ? '请对照要点自查' : result.correct ? '回答正确' : '回答有误'}
          subTitle={result.details.join(' ')}
        >
          <Paragraph>解析：{result.explanation}</Paragraph>
          <Paragraph type="secondary">
            出处：{result.source.file}
            {result.source.pages ? `，${result.source.pages}` : ''}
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
      <Paragraph type="secondary">
        已提交 {submittedCount} 题，其中自动判定正确 {correctCount} 题。进度保存在本机浏览器。
      </Paragraph>
    </section>
  )
}
