import { useMemo, useState } from 'react'
import { Alert, Anchor, Collapse, Descriptions, Segmented, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { ReviewHeader, ReviewLinks } from './ReviewChrome'
import {
  MARK_LABEL,
  SYLLABUS_RULES,
  SYLLABUS_SECTIONS,
  SYLLABUS_SOURCE,
  type SyllabusMark,
} from './syllabusData'
import './review.css'

const { Paragraph, Text } = Typography

type Filter = 'all' | 'focus' | 'skip'

function markColor(mark: SyllabusMark): string {
  if (mark === 'star') return 'green'
  if (mark === 'key') return 'cyan'
  if (mark === 'exclude') return 'red'
  if (mark === 'limit') return 'gold'
  return 'default'
}

function matchesFilter(mark: SyllabusMark, filter: Filter): boolean {
  if (filter === 'all') return true
  if (filter === 'focus') return mark === 'star' || mark === 'key'
  return mark === 'exclude' || mark === 'limit'
}

export default function SyllabusPage() {
  const [filter, setFilter] = useState<Filter>('all')
  const sections = useMemo(
    () =>
      SYLLABUS_SECTIONS.map((section) => ({
        ...section,
        items: section.items.filter((item) => matchesFilter(item.mark, filter)),
      })).filter((section) => section.items.length > 0),
    [filter],
  )

  return (
    <div className="review-page course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <ReviewHeader title="期末大纲" source={SYLLABUS_SOURCE} />
        <Alert
          type="warning"
          showIcon
          title="不在本大纲中的内容不考"
          description="站点仍讲解课件里出现的内容。大纲标明不考或只要求到某一程度的条目，本页标成「了解，非考试重点」或「只要求到这里」。"
        />
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'types', label: '考试题型', children: '名词解释、辨析与简答、计算与证明' },
            { key: 'style', label: '答题方式', children: '可以用图表或例子配文字，不需要长篇大论' },
            { key: 'focus', label: '重点标记', children: '绿色文字为重点，★ 为重中之重' },
            { key: 'format', label: '报文格式', children: '不显式考；涉及数据格式的题目会给出各个字段' },
          ]}
        />
        <div>
          <Text type="secondary">大纲自己写明的规则</Text>
          <ul>
            {SYLLABUS_RULES.map((rule) => (
              <li key={rule}>{rule}</li>
            ))}
          </ul>
        </div>
        <div>
          <Text type="secondary">按标记筛选</Text>
          <div style={{ marginTop: 8 }}>
            <Segmented
              value={filter}
              onChange={(value) => setFilter(value as Filter)}
              options={[
                { label: '全部', value: 'all' },
                { label: '重点与 ★', value: 'focus' },
                { label: '限制与不考', value: 'skip' },
              ]}
            />
          </div>
        </div>
        <div className="review-anchor">
          <Anchor
            affix={false}
            items={SYLLABUS_SECTIONS.map((section) => ({
              key: section.id,
              href: `#${section.id}`,
              title: section.title,
            }))}
          />
        </div>
        <Collapse
          defaultActiveKey={SYLLABUS_SECTIONS.map((section) => section.id)}
          items={sections.map((section) => ({
            key: section.id,
            label: <span id={section.id}>{section.title}</span>,
            children: (
              <Space orientation="vertical" size="small" style={{ width: '100%' }}>
                {section.items.map((item) => (
                  <div key={item.id}>
                    <Space wrap size={[8, 8]}>
                      <Tag color={markColor(item.mark)}>{MARK_LABEL[item.mark]}</Tag>
                      <Text className={item.mark === 'star' ? 'review-star' : undefined}>{item.text}</Text>
                    </Space>
                    <div style={{ marginTop: 4 }}>
                      {item.lectures.map((id) => (
                        <Link key={id} to={`/lectures/${id}`} style={{ marginRight: 12 }}>
                          第 {id} 讲
                        </Link>
                      ))}
                    </div>
                  </div>
                ))}
              </Space>
            ),
          }))}
        />
        <Paragraph type="secondary" style={{ marginBottom: 0 }}>
          课程介绍、综合例子和答题注意事项不在大纲分节里单列。第 20 讲把各层过程串起来，第 21 讲说明怎么写。
        </Paragraph>
        <ReviewLinks
          links={[
            { to: '/review', label: '返回复习总览' },
            { to: '/review/knowledge', label: '知识清单导读' },
            { to: '/review/exam-skills', label: '答题写法' },
          ]}
        />
      </Space>
    </div>
  )
}
