import { useCallback, useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { CompareDemo } from './anim/CompareDemo'
import { DctcpDemo } from './anim/DctcpDemo'
import { PracticeBoard } from './PracticeBoard'
import { lecture10DiagramDemo, lecture10Questions } from './questions'
import './lecture.css'

const { Paragraph, Title, Text } = Typography

export default function Lecture10Page() {
  const lecture = lectureById('10')
  const [compare, setCompare] = useState('l10-compare-start')
  const [dctcp, setDctcp] = useState('l10-dctcp-rise')
  const onCompare = useCallback((stateId: string) => setCompare(stateId), [])
  const onDctcp = useCallback((stateId: string) => setDctcp(stateId), [])

  useEffect(() => {
    rememberLecture('10')
  }, [])

  return (
    <div className="course-page lecture-stack">
      <div>
        <Text type="secondary">讲次</Text>
        <Title level={2} style={{ marginTop: 4 }}>
          10 {lecture?.title}
        </Title>
        <Paragraph>对应课件：{lecture?.courseware}</Paragraph>
      </div>
      <section className="lecture-panel">
        <Title level={3}>学习目标</Title>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: '1', label: 'CUBIC', children: '说出 CUBIC 的基本思想：窗口随距上次丢包的时间变化。' },
            { key: '2', label: 'BBR', children: '说出 BBR 的优化目标是工作在 BDP 附近。' },
            { key: '3', label: 'DCTCP', children: '说出交换机、接收端、发送端各自的任务。' },
          ]}
        />
      </section>
      <section className="lecture-panel">
        <Title level={3}>要点</Title>
        <Collapse
          items={[
            {
              key: 'cubic',
              label: 'BIC 与 CUBIC',
              children: (
                <Paragraph>
                  BIC 把窗口选择看成二分搜索。RTT 较短的连接更快到达满载窗口。CUBIC 用三次函数拟合这条曲线，窗口取决于距上次丢包的时间，大多数时间停在上次丢包窗口附近。考试要求基本思想。
                </Paragraph>
              ),
            },
            {
              key: 'bbr',
              label: 'BBR',
              children: (
                <Paragraph>
                  BBR 估计瓶颈带宽和最小往返时延，得到 BDP，并把发送量调整到 BDP 附近。传统丢包型算法会把队列填到丢包。BBR 不考算法过程。
                  <Tag style={{ marginLeft: 8 }}>状态机细节：了解，非考试重点</Tag>
                </Paragraph>
              ),
            },
            {
              key: 'dctcp',
              label: 'DCTCP',
              children: (
                <Paragraph>
                  数据中心需要低时延、高吞吐并容忍突发。交换机在队列超过 K 时标记；接收端反馈标记；发送端按拥塞程度减窗。
                  <Tag style={{ marginLeft: 8 }}>发送端计算公式：了解，非考试重点</Tag>
                </Paragraph>
              ),
            },
            {
              key: 'extra',
              label: (
                <span>
                  NewReno、SACK、Vegas、Westwood <Tag>了解，非考试重点</Tag>
                </span>
              ),
              children: (
                <Paragraph>
                  NewReno 用部分确认发现多个丢包。SACK 在选项中报告已收到的数据块。Vegas 用 RTT 估计吞吐量。Westwood 用 ACK 到达速率估计带宽，面向无线。大纲把这些列为其余补充传输层技术。
                </Paragraph>
              ),
            },
          ]}
        />
      </section>
      <Alert type="info" showIcon title="改带宽、时延或阈值 K 后，曲线、队列和窗口会按新参数重新变化。暂停会冻住当前时刻。" />
      <CompareDemo onState={onCompare} />
      <DctcpDemo onState={onDctcp} />
      <PracticeBoard
        questions={lecture10Questions}
        diagramDemo={lecture10DiagramDemo}
        demoStates={{ compare, dctcp }}
      />
    </div>
  )
}
