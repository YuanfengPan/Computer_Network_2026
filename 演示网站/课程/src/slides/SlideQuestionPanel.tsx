import { useState } from 'react'
import { Alert, Button, Checkbox, Form, Space, Typography } from 'antd'
import { formatAnswerSet, gradeSlideQuestion } from './gradeSlideQuestion'
import type { SlideQuestion } from './types'

const { Paragraph, Text, Title } = Typography

export function SlideQuestionPanel({
  lectureId,
  question,
}: {
  lectureId: string
  question: SlideQuestion
}) {
  const [selected, setSelected] = useState<string[]>([])
  const [submitted, setSubmitted] = useState(false)
  const correct = submitted && gradeSlideQuestion(question, selected)

  return (
    <section className="slide-question" aria-label={`第 ${question.page} 页练习题`} data-slide-question={question.page}>
      <Title level={5} style={{ marginTop: 0 }}>
        本页练习
      </Title>
      <Paragraph type="secondary" data-slide-kind="" style={{ marginBottom: 8 }}>
        不定项选择题：有一个或多个选项正确。请选出全部正确选项后提交。
      </Paragraph>
      <Paragraph strong data-slide-stem="">
        {question.stem}
      </Paragraph>
      <Form layout="vertical">
        <Checkbox.Group
          disabled={submitted}
          value={selected}
          onChange={(values) => setSelected(values.map(String))}
          style={{ display: 'flex', flexDirection: 'column', gap: 8 }}
        >
          {question.options.map((option) => (
            <Checkbox key={option.id} value={option.id}>
              {option.id}. {option.text}
            </Checkbox>
          ))}
        </Checkbox.Group>
      </Form>
      <Button
        type="primary"
        style={{ marginTop: 12, minHeight: 40 }}
        disabled={submitted || selected.length === 0}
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
              <Text data-slide-answer-set="">正确答案：{formatAnswerSet(question)}</Text>
              <Text>解析：{question.explanation}</Text>
              <Text type="secondary">
                出处：讲次 {lectureId} 课件第 {question.page} 页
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
