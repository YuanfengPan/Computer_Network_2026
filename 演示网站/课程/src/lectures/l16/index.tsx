import { useCallback, useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { EnhanceDemo } from './EnhanceDemo'
import { Practice } from './Practice'
import { questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture16Page() {
  const lecture = lectureById('16')
  const [demoState, setDemoState] = useState('l16-mpls-start')
  const onState = useCallback((state: string) => setDemoState(state), [])

  useEffect(() => {
    rememberLecture('16')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            16 {lecture?.title ?? '第四讲（5）网络层增强技术'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '说明 IPv6 隧道、虚电路与 MPLS 转发、基于隧道的 VPN，以及漏桶和令牌桶的差别。' },
            { key: 'points', label: '要点', children: 'IPv6 地址 128 位，首部固定 40 字节。MPLS 在链路层首部和 IP 首部之间插入标签。QoS 可用调度、整形、综合服务和区分服务。' },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Alert
          type="info"
          showIcon
          title="大纲提示"
          description="IPv6 不单独默写报文格式。与 IPv4 兼容只要求隧道。VPN 原理只要求基于隧道。SRv6 不考。"
        />
        <Collapse
          items={[
            {
              key: 'qos',
              label: '综合服务与区分服务',
              children: (
                <Paragraph>
                  综合服务用 RSVP 逐跳预留，需要路径上的路由器维护每流状态，难以大规模实现。区分服务在 DS 字段用 DSCP 分类，路由器按类别调度。
                </Paragraph>
              ),
            },
            {
              key: 'srv6',
              label: 'SRv6',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>
                    课件介绍 Segment Routing 把路径写成段列表，SRv6 使用段路由头。大纲不考 SRv6，复习时知道它是源路由增强即可。
                  </Paragraph>
                </Space>
              ),
            },
            {
              key: 'fmt',
              label: 'IPv6 报文格式细节',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>大纲不单独考 IPv6 报文格式。需要比较时，记住首部固定 40 字节、去掉首部校验和、选项放在扩展头即可。</Paragraph>
                </Space>
              ),
            },
          ]}
        />
        <EnhanceDemo onState={onState} />
        <Practice
          questions={questions}
          demoState={demoState}
          demoHint="隧道中为 l16-tunneled；第一次标签交换后、标签仍为 1029 时为 l16-label-swap；出口去标签后为 l16-label-pop；令牌速率为 2 或更高并允许突发后为 l16-token-burst。"
        />
        <Space wrap>
          <Link to="/practice/16">
            <Button>本讲练习入口</Button>
          </Link>
          <Link to="/">
            <Button>返回首页</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
