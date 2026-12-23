import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button, Col, Row, Segmented, Space, Statistic, Typography } from 'antd'
import { LECTURES, LAYER_LABEL, lectureById, type LayerId } from './catalog'
import { readLastLectureId } from '../shared/progress'

const { Paragraph, Title, Text } = Typography

const FILTERS: { label: string; value: 'all' | LayerId }[] = [
  { label: '全部', value: 'all' },
  { label: '应用层', value: 'application' },
  { label: '传输层', value: 'transport' },
  { label: '网络层', value: 'network' },
  { label: '链路层', value: 'link' },
]

const BANDS: { id: LayerId | 'physical'; label: string; y: number; lectureIds: string[] }[] = [
  { id: 'application', label: '应用层', y: 28, lectureIds: ['03', '04', '05', '06'] },
  { id: 'transport', label: '传输层', y: 108, lectureIds: ['07', '08', '09', '10', '11'] },
  { id: 'network', label: '网络层', y: 188, lectureIds: ['12', '13', '14', '15', '16'] },
  { id: 'link', label: '链路层', y: 268, lectureIds: ['17', '18', '19'] },
  { id: 'physical', label: '物理与接入', y: 348, lectureIds: ['02'] },
]

function LayerMap({ active }: { active: 'all' | LayerId }) {
  const navigate = useNavigate()
  return (
    <div className="layer-map">
      <svg viewBox="0 0 920 456" role="img" aria-label="课程五层地图">
        <rect x="0" y="0" width="920" height="456" fill="#f8fbfe" />
        {BANDS.map((band) => {
          const dim = active !== 'all' && band.id !== active
          return (
            <g key={band.id} opacity={dim ? 0.28 : 1}>
              <rect x="16" y={band.y} width="888" height="68" rx="8" fill="#e8f1fa" stroke="#9bb8d4" />
              <text x="32" y={band.y + 40} fontSize="16" fill="#0f3d68">
                {band.label}
              </text>
              {band.lectureIds.map((id, index) => {
                const lecture = lectureById(id)
                if (!lecture) return null
                const x = 160 + index * 140
                return (
                  <g
                    key={id}
                    role="link"
                    aria-label={`地图：${lecture.id} ${lecture.shortTitle}`}
                    tabIndex={0}
                    style={{ cursor: 'pointer' }}
                    onClick={() => navigate(lecture.path)}
                    onKeyDown={(event) => {
                      if (event.key === 'Enter' || event.key === ' ') {
                        event.preventDefault()
                        navigate(lecture.path)
                      }
                    }}
                  >
                    <rect x={x} y={band.y + 14} width="124" height="40" rx="6" fill="#0f3d68" />
                    <text x={x + 62} y={band.y + 39} fontSize="12" fill="#fff" textAnchor="middle">
                      {lecture.id} {lecture.shortTitle}
                    </text>
                  </g>
                )
              })}
            </g>
          )
        })}
        <text x="32" y="444" fontSize="13" fill="#4a6278">
          第 01、20、21 讲不画在某一层上，可用上方按钮或导航进入。
        </text>
      </svg>
    </div>
  )
}

export function HomePage() {
  const [filter, setFilter] = useState<'all' | LayerId>('all')
  const lastId = readLastLectureId()
  const continueLecture = lectureById(lastId ?? '01') ?? LECTURES[0]
  const visibleCount = useMemo(
    () => (filter === 'all' ? LECTURES.length : LECTURES.filter((item) => item.layer === filter).length),
    [filter],
  )

  return (
    <div className="course-page">
      <Title level={2}>计算机网络（2026 秋）</Title>
      <Paragraph>
        按课件讲次学习。首页用地图而不是一排相同卡片列出全部内容。各讲正文、动画和题目尚未接入，点进讲次会看到未完成说明。
      </Paragraph>
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={12} md={6}>
          <Statistic title="讲次" value={21} suffix="讲" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="当前筛选" value={visibleCount} suffix="讲" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="实验入口" value={4} suffix="项" />
        </Col>
        <Col xs={12} md={6}>
          <Statistic title="复习入口" value={4} suffix="项" />
        </Col>
      </Row>
      <Space wrap style={{ marginBottom: 16 }}>
        <Link to={continueLecture.path}>
          <Button type="primary">继续学习：{continueLecture.id} {continueLecture.shortTitle}</Button>
        </Link>
        <Link to="/labs">
          <Button>实验</Button>
        </Link>
        <Link to="/review">
          <Button>复习</Button>
        </Link>
        <Link to="/practice">
          <Button>练习</Button>
        </Link>
        <Link to="/lectures/01">
          <Button>01 课程介绍</Button>
        </Link>
        <Link to="/lectures/20">
          <Button>20 综合例子</Button>
        </Link>
        <Link to="/lectures/21">
          <Button>21 答题注意</Button>
        </Link>
      </Space>
      <div style={{ marginBottom: 12 }}>
        <Text type="secondary">按层次查看地图</Text>
        <div style={{ marginTop: 8 }}>
          <Segmented
            value={filter}
            onChange={(value) => setFilter(value as 'all' | LayerId)}
            options={FILTERS}
          />
        </div>
      </div>
      <LayerMap active={filter} />
      <Paragraph type="secondary" style={{ marginTop: 12 }}>
        {LAYER_LABEL.intro}见第 01、02 讲；第 20、21 讲为综合例子与答题注意。物理与接入画在最下层，对应第 02 讲中的介质与接入。
      </Paragraph>
    </div>
  )
}
