import type { ReactNode } from 'react'
import { Button, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'
import './labs.css'

const { Title, Text } = Typography

export function LabChrome({
  title,
  courseware,
  children,
  extraLinks = [],
}: {
  title: string
  courseware?: string
  children: ReactNode
  extraLinks?: { to: string; label: string }[]
}) {
  return (
    <div className="course-page lab-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">实验</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {title}
          </Title>
        </div>
        {courseware ? (
          <Descriptions
            bordered
            size="small"
            column={1}
            items={[{ key: 'courseware', label: '对应材料', children: courseware }]}
          />
        ) : null}
        {children}
        <Space wrap>
          {extraLinks.map((link) => (
            <Link key={link.to} to={link.to}>
              <Button>{link.label}</Button>
            </Link>
          ))}
        </Space>
      </Space>
    </div>
  )
}
