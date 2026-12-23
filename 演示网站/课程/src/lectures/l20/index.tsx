import { useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Steps, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import './lecture.css'
import { PracticePanel } from './PracticePanel'
import { questions20 } from './questions'
import { VisitDemo } from './VisitDemo'
import type { VisitScenario } from './visitModel'

const { Paragraph, Title, Text } = Typography

export default function Lecture20Page() {
  const lecture = lectureById('20')
  const [scenario, setScenario] = useState<VisitScenario>('full')
  const [demoState, setDemoState] = useState('l20-start')

  useEffect(() => {
    rememberLecture('20')
  }, [])

  return (
    <div className="course-page l20-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            20 {lecture?.title ?? '综合例子'}
          </Title>
          <Paragraph>对应课件：{lecture?.courseware ?? '课程资料/01-课件/综合例子.pptx'}</Paragraph>
        </div>

        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            {
              key: 'goal',
              label: '学习目标',
              children: '把 DHCP、ARP、DNS、TCP 和 HTTP 串成一次可单步的上网过程，并看清封装、广播和逐跳转发。',
            },
            {
              key: 'points',
              label: '要点',
              children: '主机先取得自身 IP、网关 IP 和 DNS IP。发 DNS 前要用 ARP 得到网关 MAC。路由器按路由表转发 IP，链路层地址逐跳改写。',
            },
            {
              key: 'anim',
              label: '交互动画',
              children: '同一条过程可以播放、暂停、单步和重置。可改成 ARP 回复丢失，或改成已经缓存网关 MAC。',
            },
            { key: 'practice', label: '本讲练习', children: '12 题，其中读图题绑定演示状态。' },
            {
              key: 'courseware',
              label: '对应课件',
              children: lecture?.courseware ?? '课程资料/01-课件/综合例子.pptx',
            },
          ]}
        />

        <Alert
          type="info"
          showIcon
          title="场景"
          description="笔记本电脑连上网线，访问 www.google.com。校园网是 68.80.2.0/24，运营商网络是 68.80.0.0/13，Google 网络是 64.233.160.0/19，Web 服务器是 64.233.169.105。路由器运行 DHCP。动画里的主机地址、DNS 地址和 MAC 是为了把课件步骤画清楚而补上的演示地址，课件正文没有给出这些具体值。"
        />

        <Steps
          direction="vertical"
          current={-1}
          items={[
            { title: '连网准备', description: 'DHCP Discover、Offer、Request、ACK。Discover 和 Request 在局域网广播。' },
            { title: 'ARP', description: '广播查询网关 MAC，路由器单播回复自己的 MAC。' },
            { title: 'DNS', description: '查询经第一跳路由器到达 DNS 服务器，返回 www.google.com 的 IP。' },
            { title: 'TCP', description: 'SYN、SYNACK、ACK，连接建立。' },
            { title: 'HTTP', description: '请求和响应经过已建立的 TCP 连接，浏览器显示页面。' },
          ]}
        />

        <Collapse
          items={[
            {
              key: 'encap',
              label: '封装与交换机学习',
              children: (
                <Paragraph>
                  DHCP Discover 经过 UDP、IP 和 802.3 以太网封装。交换机逆向学习源 MAC：先记下主机，再在 Offer 返回时记下路由器。Offer 按 MAC 表转发给主机。
                </Paragraph>
              ),
            },
            {
              key: 'route',
              label: '路由表从哪里来',
              children: (
                <Paragraph>
                  第 6 页写明，路由器解封装以太网头部后按路由表转发，路由表由 RIP、OSPF、BGP 得到。
                  <Tag style={{ marginLeft: 8 }}>了解，非考试重点</Tag>
                  RIP 与 OSPF 的协议细节不作为考试重点。BGP 通告与策略仍属于大纲范围，本讲只使用“按路由表转发”这一结论。
                </Paragraph>
              ),
            },
            {
              key: 'http',
              label: 'HTTP 放在 TCP 之后',
              children: (
                <Paragraph>
                  主机先打开到 Web 服务器的 TCP 连接。SYN 被路由到 64.233.169.105，服务器返回 SYNACK，主机发送 ACK 后连接建立，然后才发送 HTTP 请求。响应返回后，页面显示出来。
                </Paragraph>
              ),
            },
          ]}
        />

        <section>
          <Title level={3}>完整上网过程</Title>
          <Paragraph className="l20-demo-note">
            默认场景按课件五步走完。改成“ARP 回复丢失”后，过程停在 DNS 之前。改成“已缓存网关 MAC”后，不再发送 ARP 广播。暂停会冻住正在移动的分组和过程时钟。
          </Paragraph>
          <VisitDemo scenario={scenario} onScenario={setScenario} onState={setDemoState} />
        </section>

        <PracticePanel title="本讲练习" questions={questions20} currentState={demoState} />

        <Space wrap>
          <Link to={lecture?.practicePath ?? '/practice/20'}>
            <Button>练习中心入口</Button>
          </Link>
          <Link to="/lectures/19">
            <Button>上一讲 无线网络</Button>
          </Link>
          <Link to="/lectures/21">
            <Button>下一讲 答题注意</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
