import { useCallback, useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { Practice } from './Practice'
import { ProtocolDemo } from './ProtocolDemo'
import { questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture13Page() {
  const lecture = lectureById('13')
  const [demoState, setDemoState] = useState('l13-dhcp-discover')
  const onState = useCallback((state: string) => setDemoState(state), [])

  useEffect(() => {
    rememberLecture('13')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            13 {lecture?.title ?? '第四讲（2）网络层协议'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '说明 IPv4 的寻址与分片，并能按过程描述 ARP、DHCP、NAT 以及 Ping、Traceroute。' },
            { key: 'points', label: '要点', children: 'IP 地址按接口分配。子网内用 MAC 转发，跨子网先交给网关。NAT 改写地址和端口。ICMP 装在 IP 中，用于差错报告和查询。' },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Alert
          type="info"
          showIcon
          title="大纲提示"
          description="分类地址与特殊 IP 不考。IPv4 各字段不单独默写。ICMP 了解 Ping 与 Traceroute 流程，不要求具体编码值。"
        />
        <Collapse
          items={[
            {
              key: 'forward',
              label: '子网内与跨子网转发',
              children: (
                <Paragraph>
                  同一子网内，主机用 ARP 得到目的主机 MAC，帧直接发给对方。跨子网时，帧的目的 MAC 是网关接口，IP 目的地址仍是最终主机。路由器每个接口有自己的 IP 和 MAC。
                </Paragraph>
              ),
            },
            {
              key: 'class',
              label: '分类地址与特殊 IP',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>
                    课件介绍了 A/B/C 类地址，以及全 0、全 1、127.0.0.0/8 等特殊地址。大纲不考这些内容，练习只保留一道了解题。
                  </Paragraph>
                </Space>
              ),
            },
            {
              key: 'icmp',
              label: 'ICMP 编码值',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>
                    课件列出了 ICMP 类型和代码，例如超时、端口不可达、回送请求。考试了解 Ping 与 Traceroute 的流程，不要求记住具体编码值。
                  </Paragraph>
                </Space>
              ),
            },
          ]}
        />
        <ProtocolDemo onState={onState} />
        <Practice
          questions={questions}
          demoState={demoState}
          demoHint="DHCP 走到 ACK 后状态为 l13-dhcp-ack；ARP 写入表后为 l13-arp-cached；NAT 写入表后为 l13-nat-mapped；分片重组后为 l13-frag-reassembled。"
        />
        <Space wrap>
          <Link to="/practice/13">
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
