import { useState } from 'react'
import { Alert, Button, Form, Radio, Space, Typography } from 'antd'
import type { SlideQuestion } from './types'

const { Paragraph, Text, Title } = Typography

export function SlideQuestionPanel({
  lectureId,
  question,
}: {
  lectureId: string
  question: SlideQuestion
}) {
  const [choice, setChoice] = useState('')
  const [submitted, setSubmitted] = useState(false)
  const correct = submitted && choice === question.answer

  return (
    <section className="slide-question" aria-label={`第 ${question.page} 页练习题`} data-slide-question={question.page}>
      <Title level={5} style={{ marginTop: 0 }}>
        本页练习
      </Title>
      <Paragraph strong data-slide-stem="">
        {question.stem}
      </Paragraph>
      <Form layout="vertical">
        <Radio.Group
          disabled={submitted}
          value={choice}
          onChange={(event) => setChoice(event.target.value)}
          style={{ display: 'flex', flexDirection: 'column', gap: 8 }}
        >
          {question.options.map((option) => (
            <Radio key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Radio>
          ))}
        </Radio.Group>
      </Form>
      <Button
        type="primary"
        style={{ marginTop: 12, minHeight: 40 }}
        disabled={submitted || !choice}
        onClick={() => setSubmitted(true)}
      >
        提交本题
      </Button>
      {submitted ? (
        <Alert
          style={{ marginTop: 12 }}
          type={correct ? 'success' : 'error'}
          showIcon
          title={correct ? '回答正确' : '回答有误'}
          description={
            <Space orientation="vertical">
              <Text>解析：{question.explanation}</Text>
              <Text type="secondary">出处：讲次 {lectureId} 课件第 {question.page} 页</Text>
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
