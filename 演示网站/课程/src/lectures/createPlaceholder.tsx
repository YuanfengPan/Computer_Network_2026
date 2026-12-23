import { useEffect } from 'react'
import { Alert, Button, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../app/catalog'
import { UnfinishedPage } from '../shared/pages/UnfinishedPage'
import { rememberLecture } from '../shared/progress'

const { Title, Text } = Typography

export function LecturePlaceholder({ id }: { id: string }) {
  const lecture = lectureById(id)

  useEffect(() => {
    if (lecture) rememberLecture(lecture.id)
  }, [lecture])

  if (!lecture) {
    return (
      <UnfinishedPage
        title="未知讲次"
        kindLabel="讲次"
        unfinishedText="本讲页面尚未完成。交互动画尚未制作，本页不会展示占位动画。"
      />
    )
  }

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {lecture.id} {lecture.title}
          </Title>
        </div>
        <Alert
          type="warning"
          showIcon
          title="本讲页面尚未完成"
          description="交互动画尚未制作。本页不会展示占位动画，也不会假装演示已经可用。练习题也还没有写入。"
        />
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '尚未写入' },
            { key: 'points', label: '要点', children: '尚未写入' },
            { key: 'anim', label: '交互动画', children: '尚未制作' },
            { key: 'practice', label: '本讲练习', children: '尚未接入' },
            { key: 'courseware', label: '对应课件', children: lecture.courseware },
          ]}
        />
        <Space wrap>
          <Link to={lecture.practicePath}>
            <Button>本讲练习入口</Button>
          </Link>
          <Link to="/">
            <Button>返回首页</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
