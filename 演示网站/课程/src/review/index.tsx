import { Alert, Col, Row, Statistic, Steps, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { ReviewHeader, ReviewLinks } from './ReviewChrome'
import './review.css'

const { Paragraph } = Typography

export default function ReviewOverview() {
  return (
    <div className="review-page course-page">
      <ReviewHeader title="复习总览" />
      <Paragraph>
        先看期末大纲，确认范围、重点和不考项；再用知识清单核对各讲有没有漏点，并回到对应讲次。答题写法按第
        21 讲练习。2022 考题只作导读，课件写明知识点可能重复考，但原题绝对不考。
      </Paragraph>
      <Alert
        type="info"
        showIcon
        title="复习时怎么用这些页"
        description="知识清单不能代替课件。大纲标明不考的内容，讲次里仍可能出现，复习页会写成「了解，非考试重点」。"
        style={{ marginBottom: 16 }}
      />
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={12} md={6}>
          <Statistic title="复习入口" value={4} suffix="页" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="知识清单" value={21} suffix="份" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="2022 大题" value={8} suffix="道" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="期末题型" value={3} suffix="类" />
        </Col>
      </Row>
      <Steps
        direction="vertical"
        size="small"
        current={-1}
        items={[
          {
            title: <Link to="/review/syllabus">期末大纲</Link>,
            description: '范围、绿色重点、★ 重中之重，以及不考项。',
          },
          {
            title: <Link to="/review/knowledge">知识清单导读</Link>,
            description: '21 份清单各覆盖什么，并链回对应讲次。',
          },
          {
            title: <Link to="/review/exam-skills">答题写法</Link>,
            description: '名词解释、步骤分和证明题怎么写。',
          },
          {
            title: <Link to="/review/2022">2022 考题导读</Link>,
            description: '八道大题与重绘插图。试卷没有官方答案。',
          },
        ]}
      />
      <div style={{ marginTop: 16 }}>
        <ReviewLinks
          links={[
            { to: '/review/syllabus', label: '期末大纲' },
            { to: '/review/knowledge', label: '知识清单导读' },
            { to: '/review/exam-skills', label: '答题写法' },
            { to: '/review/2022', label: '2022 考题导读' },
            { to: '/lectures/21', label: '第 21 讲' },
          ]}
        />
      </div>
    </div>
  )
}
