import { useCallback, useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { CongestionDemo } from './anim/CongestionDemo'
import { FlowDemo } from './anim/FlowDemo'
import { HandshakeDemo } from './anim/HandshakeDemo'
import { PracticeBoard } from './PracticeBoard'
import { lecture09DiagramDemo, lecture09Questions } from './questions'
import './lecture.css'

const { Paragraph, Title } = Typography

export default function Lecture09Page() {
  const lecture = lectureById('09')
  const [handshake, setHandshake] = useState('l09-hs-idle')
  const [flow, setFlow] = useState('l09-flow-open')
  const [congestion, setCongestion] = useState('l09-cc-slow')
  const onHandshake = useCallback((stateId: string) => setHandshake(stateId), [])
  const onFlow = useCallback((stateId: string) => setFlow(stateId), [])
  const onCongestion = useCallback((stateId: string) => setCongestion(stateId), [])

  useEffect(() => {
    rememberLecture('09')
  }, [])

  return (
    <div className="course-page lecture-stack">
      <div>
        <TextTitle />
        <Title level={2} style={{ marginTop: 4 }}>
          09 {lecture?.title}
        </Title>
        <Paragraph>对应课件：{lecture?.courseware}。TCP 报文格式按大纲不单独默写，题目若涉及字段会给出含义。</Paragraph>
      </div>
      <section id="goal" className="lecture-panel">
        <Title level={3}>学习目标</Title>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: '1', label: '连接', children: '说明两次握手为何失败，并按状态说出三次握手和四次挥手。' },
            { key: '2', label: '流量控制', children: '计算接收窗口，解释零窗口探测和糊涂窗口的处理。' },
            { key: '3', label: '拥塞控制', children: '区分慢启动、拥塞避免、超时与快速恢复，比较 Tahoe 与 Reno。' },
          ]}
        />
      </section>
      <section className="lecture-panel">
        <Title level={3}>要点</Title>
        <Collapse
          items={[
            {
              key: 'fmt',
              label: '序号、确认与窗口字段',
              children: (
                <Paragraph>
                  发送序号是载荷第一个字节的序号，确认序号是期望接收的下一个字节。接收窗口告诉发送方还能收多少字节。SYN、FIN 用于建立和关闭连接。MSS 通常声明 1460 字节。
                </Paragraph>
              ),
            },
            {
              key: 'hs',
              label: '三次握手与四次挥手',
              children: (
                <Paragraph>
                  建立连接要双方同意并初始化序号。两次握手在延迟和重传下会失败。关闭时任一方发 FIN，FIN 需要确认；发出 FIN 后不能再发数据，但仍可发 ACK。TIME_WAIT 等待 2 倍最大报文生存时间。
                </Paragraph>
              ),
            },
            {
              key: 'flow',
              label: '流量控制',
              children: (
                <Paragraph>
                  接收窗口等于缓存减去已收未读。零窗口时发送方停止，并用坚持定时器做零窗口探测。糊涂窗口方面，Clark 策略在窗口达到缓存一半或一个 MSS 的较小值之前继续通告零窗口；Nagle 算法在有未确认数据时先积聚字节。
                </Paragraph>
              ),
            },
            {
              key: 'cc',
              label: '拥塞控制',
              children: (
                <Paragraph>
                  慢启动从 1 MSS 开始，每收到一个 ACK 增加 1 MSS。拥塞避免每个 RTT 大约增加 1 MSS。超时则 cwnd 回到 1。Reno 在 3 个重复 ACK 后快速恢复。AIMD 让参数相同的连接趋向公平；RTT 或 MSS 不同，或应用开多条连接时，不能保证公平。
                </Paragraph>
              ),
            },
            {
              key: 'sec',
              label: (
                <span>
                  SYN 洪泛与端口扫描 <Tag>了解，非考试重点</Tag>
                </span>
              ),
              children: (
                <Paragraph>
                  服务器收到 SYN 后分配资源，SYN 超时典型 30–120 秒。伪造源地址的大量 SYN 会占满半连接。端口扫描根据 SYN 或 FIN 探测的响应判断端口是否有服务。这些安全现象课件有讲解，期末大纲未把它列为传输层重点。
                </Paragraph>
              ),
            },
          ]}
        />
      </section>
      <Alert
        type="info"
        showIcon
        title="动画都可以播放、暂停、单步和重置。暂停会冻住正在飞行的报文、计时器和窗口。"
      />
      <div id="demo" className="lecture-stack">
        <HandshakeDemo onState={onHandshake} />
        <FlowDemo onState={onFlow} />
        <CongestionDemo onState={onCongestion} />
      </div>
      <div id="practice">
        <PracticeBoard
          questions={lecture09Questions}
          diagramDemo={lecture09DiagramDemo}
          demoStates={{ handshake, flow, congestion }}
        />
      </div>
    </div>
  )
}

function TextTitle() {
  return <Typography.Text type="secondary">讲次</Typography.Text>
}
