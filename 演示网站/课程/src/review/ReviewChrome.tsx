import type { ReactNode } from 'react'
import { Button, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'

const { Text, Title } = Typography

export function ReviewHeader({
  title,
  source,
}: {
  title: string
  source?: string
}) {
  return (
    <div>
      <Text className="review-kicker">复习</Text>
      <Title level={2} style={{ marginTop: 4, marginBottom: source ? 8 : 0 }}>
        {title}
      </Title>
      {source ? (
        <Text type="secondary">依据：{source}</Text>
      ) : null}
    </div>
  )
}

export function ReviewLinks({
  links,
}: {
  links: { to: string; label: string }[]
}) {
  return (
    <div className="review-actions">
      {links.map((link) => (
        <Link key={link.to} to={link.to}>
          <Button>{link.label}</Button>
        </Link>
      ))}
    </div>
  )
}

export function FigureFrame({
  title,
  note,
  children,
}: {
  title: string
  note: string
  children: ReactNode
}) {
  return (
    <div>
      <Text strong>{title}</Text>
      <div className="review-figure" style={{ marginTop: 8 }}>
        {children}
      </div>
      <p className="review-figure-note">{note}</p>
    </div>
  )
}

export function LectureButtons({ ids }: { ids: string[] }) {
  return (
    <Space wrap>
      {ids.map((id) => (
        <Link key={id} to={`/lectures/${id}`}>
          <Button size="small">第 {id} 讲</Button>
        </Link>
      ))}
    </Space>
  )
}
