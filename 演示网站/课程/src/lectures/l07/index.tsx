import { useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { ChecksumDemo } from './ChecksumDemo'
import { DemuxDemo } from './DemuxDemo'
import type { ChecksumFault, ChecksumScene } from './checksumModel'
import type { DemuxMode, DestPort } from './demuxModel'
import './lecture.css'
import { PracticePanel } from './PracticePanel'
import { questions07 } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture07Page() {
  const lecture = lectureById('07')
  const [mode, setMode] = useState<DemuxMode>('udp')
  const [destPort, setDestPort] = useState<DestPort>(6428)
  const [sameClientPort, setSameClientPort] = useState(false)
  const [demuxState, setDemuxState] = useState('l07-demux-ready')
  const [scene, setScene] = useState<ChecksumScene>('slide')
  const [fault, setFault] = useState<ChecksumFault>('none')
  const [checksumState, setChecksumState] = useState('l07-ck-start')

  return (
    <div className="course-page l07-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            07 {lecture?.title ?? '第三讲（1）基本概念与 UDP'}
          </Title>
          <Paragraph>对应课件：{lecture?.courseware ?? '课程资料/01-课件/第三讲_传输层(1)基本概念、UDP.pptx'}</Paragraph>
        </div>

        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            {
              key: 'goal',
              label: '学习目标',
              children: '分清主机到主机与进程到进程，掌握端口、复用与分用，以及 UDP 校验和的计算和局限。',
            },
            {
              key: 'points',
              label: '要点',
              children: '传输层提供进程到进程通信。UDP 套接字由 IP 和端口标识；TCP 连接套接字由四元组标识。UDP 校验和可选，计算时包含伪首部。',
            },
            {
              key: 'anim',
              label: '交互动画',
              children: '改目的端口，观察 UDP 报文进入哪个套接字；再逐步做校验和相加、回卷、取反和接收检验。',
            },
            { key: 'practice', label: '本讲练习', children: '12 题，读图题绑定演示状态。' },
            {
              key: 'courseware',
              label: '对应课件',
              children: lecture?.courseware ?? '课程资料/01-课件/第三讲_传输层(1)基本概念、UDP.pptx',
            },
          ]}
        />

        <Alert
          type="info"
          showIcon
          title="传输层能做什么、不能做什么"
          description="网络层尽力而为，不保证交付、按序、完整、延迟和带宽。传输层可以做差错恢复和重排序，但不能保证延迟和带宽。UDP 提供数据报和可选检错；TCP 提供字节流、可靠传输、流量控制和拥塞控制。"
        />

        <Collapse
          items={[
            {
              key: 'port',
              label: '套接字与端口',
              children: (
                <Paragraph>
                  套接字是应用层和传输层的接口。端口号是 16 比特。熟知端口 0～1023，例如 HTTP 80、SSH 22。客户通常由系统分配端口，服务器绑定指定端口。报文段携带源端口和目的端口。
                </Paragraph>
              ),
            },
            {
              key: 'mux',
              label: '复用与分用',
              children: (
                <Paragraph>
                  发送端复用：传输层从多个套接字收集数据，交给网络层。接收端分用：按套接字标识交付。UDP 看目的 IP 和目的端口。TCP 服务器有一个监听套接字和多个连接套接字，连接套接字只接收四元组匹配的报文段。UDP 保留报文边界，每次接收一个报文；TCP 是字节流，一次读取若干字节。
                </Paragraph>
              ),
            },
            {
              key: 'udp',
              label: 'UDP 服务、校验和与缓冲区',
              children: (
                <Paragraph>
                  UDP 把主机间交付提升为进程间交付，检错可选。校验和把 16 位字相加，进位回卷，再取反。计算范围包括伪首部、UDP 首部和数据，计算时校验和字段填 0。接收方求和为 0xFFFF 则认为没有错误。同一位成对翻转可能漏检。常见实现没有 UDP 发送缓冲，但有接收缓冲；一次接收得到一个报文，下一次可能来自另一个发送方。UDP 适合延迟敏感或单次请求响应的应用，例如流媒体和 DNS。若应用需要可靠传输，由应用层自己实现。
                </Paragraph>
              ),
            },
          ]}
        />

        <section>
          <Title level={3}>复用与分用</Title>
          <Paragraph className="l07-demo-note">
            课件第 13 页：进程 P3 绑定 6428，进程 P1 绑定 5775，进程 P4 绑定 9157。默认目的端口 6428，两个报文都进入 P3。改成 5775 或 9157，报文会进入另一个套接字；改成 9999 则丢弃。切到 TCP 后，目的端口同为 80，交付改看源端口。
          </Paragraph>
          <DemuxDemo
            mode={mode}
            destPort={destPort}
            sameClientPort={sameClientPort}
            onMode={setMode}
            onDestPort={setDestPort}
            onSameClientPort={setSameClientPort}
            onState={setDemuxState}
          />
        </section>

        <section>
          <Title level={3}>UDP 校验和</Title>
          <Paragraph className="l07-demo-note">
            默认重做课件第 23 页的两个 16 位整数。也可以改看带伪首部的 UDP 例子，并注入地址错误、成对翻转或关闭校验和。
          </Paragraph>
          <ChecksumDemo
            scene={scene}
            fault={fault}
            onScene={setScene}
            onFault={setFault}
            onState={setChecksumState}
          />
        </section>

        <PracticePanel
          title="本讲练习"
          questions={questions07}
          demuxState={demuxState}
          checksumState={checksumState}
        />

        <Space wrap>
          <Link to={lecture?.practicePath ?? '/practice/07'}>
            <Button>练习中心入口</Button>
          </Link>
          <Link to="/lectures/06">
            <Button>上一讲 Socket</Button>
          </Link>
          <Link to="/">
            <Button>返回首页</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
