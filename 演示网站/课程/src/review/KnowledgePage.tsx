import { useMemo, useState } from 'react'
import { Alert, Button, Input, Table, Typography } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { Link } from 'react-router-dom'
import { KNOWLEDGE_GUIDES, KNOWLEDGE_SOURCE_NOTE, type KnowledgeGuide } from './knowledgeData'
import { ReviewHeader, ReviewLinks } from './ReviewChrome'
import './review.css'

const { Paragraph } = Typography

export default function KnowledgePage() {
  const [query, setQuery] = useState('')
  const rows = useMemo(() => {
    const needle = query.trim()
    if (!needle) return KNOWLEDGE_GUIDES
    return KNOWLEDGE_GUIDES.filter((item) =>
      [item.id, item.title, item.coverage, item.notes.join(' ')].some((text) => text.includes(needle)),
    )
  }, [query])

  const columns: ColumnsType<KnowledgeGuide> = [
    {
      title: '编号',
      dataIndex: 'id',
      width: 72,
    },
    {
      title: '知识清单',
      dataIndex: 'title',
      render: (title: string, record) => (
        <div>
          <div>{title}</div>
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
            {record.file}
          </Typography.Text>
        </div>
      ),
    },
    {
      title: '覆盖',
      dataIndex: 'coverage',
    },
    {
      title: '大纲提示',
      dataIndex: 'notes',
      render: (notes: string[]) => (
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          {notes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      ),
    },
    {
      title: '回到讲次',
      dataIndex: 'lecturePath',
      width: 120,
      render: (path: string, record) => (
        <Link to={path}>
          <Button>第 {record.id} 讲</Button>
        </Link>
      ),
    },
  ]

  return (
    <div className="review-page course-page">
      <ReviewHeader title="知识清单导读" source="复习资料/知识清单/" />
      <Paragraph>{KNOWLEDGE_SOURCE_NOTE}</Paragraph>
      <Alert
        type="info"
        showIcon
        title="先看讲次，再用清单核对"
        description="每一行都链回对应讲次。大纲标明不考的点，提示里写成了解或非考试重点。"
        style={{ marginBottom: 16 }}
      />
      <Input.Search
        allowClear
        placeholder="按编号、标题或覆盖内容查找"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        style={{ marginBottom: 12, maxWidth: 420 }}
      />
      <div className="review-table-wrap">
        <Table
          rowKey="id"
          size="small"
          pagination={false}
          columns={columns}
          dataSource={rows}
          scroll={{ x: 860 }}
        />
      </div>
      <div style={{ marginTop: 16 }}>
        <ReviewLinks
          links={[
            { to: '/review', label: '返回复习总览' },
            { to: '/review/syllabus', label: '期末大纲' },
          ]}
        />
      </div>
    </div>
  )
}
