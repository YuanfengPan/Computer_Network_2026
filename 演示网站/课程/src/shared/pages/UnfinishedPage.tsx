import { Alert, Button, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'

const { Paragraph, Title, Text } = Typography

export function UnfinishedPage({
  title,
  kindLabel,
  unfinishedText,
  courseware,
  extraLinks = [],
}: {
  title: string
  kindLabel: string
  unfinishedText: string
  courseware?: string
  extraLinks?: { to: string; label: string }[]
}) {
  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">{kindLabel}</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {title}
          </Title>
        </div>
        <Alert type="warning" showIcon title="页面尚未完成" description={unfinishedText} />
        {courseware ? (
          <Descriptions
            bordered
            size="small"
            column={1}
            items={[{ key: 'courseware', label: '对应课件', children: courseware }]}
          />
        ) : null}
        <Paragraph type="secondary" style={{ marginBottom: 0 }}>
          这里只保留站点骨架。讲解、交互动画和练习题将在后续切片中按课件补齐。
        </Paragraph>
        {extraLinks.length > 0 ? (
          <Space wrap>
            {extraLinks.map((link) => (
              <Link key={link.to} to={link.to}>
                <Button>{link.label}</Button>
              </Link>
            ))}
          </Space>
        ) : null}
      </Space>
    </div>
  )
}
