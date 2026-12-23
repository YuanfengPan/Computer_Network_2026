import { useCallback, useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { HandshakeDemo } from './anim/HandshakeDemo'
import { StreamDemo } from './anim/StreamDemo'
import { DccpDemo, MptcpDemo } from './anim/SideDemo'
import { PracticeBoard } from './PracticeBoard'
import { lecture11DiagramDemo, lecture11Questions } from './questions'
import './lecture.css'

const { Paragraph, Title, Text } = Typography

export default function Lecture11Page() {
  const lecture = lectureById('11')
  const [handshake, setHandshake] = useState('l11-tcp-hs')
  const [stream, setStream] = useState('l11-stream-start')
  const [mptcp, setMptcp] = useState('l11-mptcp-start')
  const onHandshake = useCallback((stateId: string) => setHandshake(stateId), [])
  const onStream = useCallback((stateId: string) => setStream(stateId), [])
  const onMptcp = useCallback((stateId: string) => setMptcp(stateId), [])

  useEffect(() => {
    rememberLecture('11')
  }, [])

  return (
    <div className="course-page lecture-stack">
      <div>
        <Text type="secondary">讲次</Text>
        <Title level={2} style={{ marginTop: 4 }}>
          11 {lecture?.title}
        </Title>
        <Paragraph>对应课件：{lecture?.courseware}。封面仍写 2025 年秋，内容按当前课件使用。</Paragraph>
      </div>
      <section className="lecture-panel">
        <Title level={3}>学习目标</Title>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: '1', label: 'QUIC 位置', children: '说明 QUIC 基于 UDP，并替代 TCP、TLS 和部分 HTTP 功能。' },
            { key: '2', label: '优势', children: '比较握手往返，说明多 stream 如何避免队头阻塞。' },
            { key: '3', label: '范围', children: 'QUIC 考体系架构与优势，实现方式不要求。' },
          ]}
        />
      </section>
      <section className="lecture-panel">
        <Title level={3}>要点</Title>
        <Collapse
          items={[
            {
              key: 'quic',
              label: 'QUIC',
              children: (
                <Paragraph>
                  QUIC 在用户态实现，建议端口 UDP 443。一条连接可有多个 stream，一个报文可含多个 stream 的数据。packet number 单调递增，重传也用新编号。Connection ID 使 IP 或端口变化后仍能识别原连接。HTTP/3 使用 QUIC。
                  <Tag style={{ marginLeft: 8 }}>实现方式：了解，非考试重点</Tag>
                </Paragraph>
              ),
            },
            {
              key: 'dccp',
              label: (
                <span>
                  DCCP <Tag>了解，非考试重点</Tag>
                </span>
              ),
              children: <Paragraph>DCCP 是 UDP 加拥塞控制，面向连接，提供不可靠数据报，没有流量控制。序号和确认用于拥塞控制。</Paragraph>,
            },
            {
              key: 'mptcp',
              label: (
                <span>
                  MPTCP <Tag>了解，非考试重点</Tag>
                </span>
              ),
              children: (
                <Paragraph>
                  MPTCP 位于套接字和 TCP 之间，对应用呈现一条连接，并把数据分到多条子流。当前状态记录：{mptcp}。
                </Paragraph>
              ),
            },
          ]}
        />
      </section>
      <Alert type="info" showIcon title="握手报文和多流报文都会随时间移动。暂停后它们停在当时的位置。" />
      <HandshakeDemo onState={onHandshake} />
      <StreamDemo onState={onStream} />
      <DccpDemo />
      <MptcpDemo onState={onMptcp} />
      <PracticeBoard
        questions={lecture11Questions}
        diagramDemo={lecture11DiagramDemo}
        demoStates={{ handshake, stream }}
      />
    </div>
  )
}
