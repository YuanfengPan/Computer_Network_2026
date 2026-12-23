import { useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { Lecture18Demo } from './Demo'
import { PracticePanel } from './PracticePanel'
import { questions } from './questions'
import './lecture.css'

const { Paragraph, Title, Text } = Typography

export { questions }

export default function Lecture18Page() {
  const lecture = lectureById('18')
  const [demoState, setDemoState] = useState('l18-learn-running')

  return (
    <div className="course-page lecture-stack">
      <div>
        <Text type="secondary">讲次</Text>
        <Title level={2} style={{ marginTop: 4 }}>
          18 {lecture?.title ?? '第五讲（2）有线局域网'}
        </Title>
        <Paragraph>
          局域网内部按 MAC 地址传送帧。交换机靠逆向学习决定转发、过滤或泛洪；跨交换机的 VLAN 要在 trunk 上加标签；跨子网时 IP 地址保持到目的主机。
        </Paragraph>
      </div>

      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          {
            key: 'goal',
            label: '学习目标',
            children: '能根据 MAC 地址表判断交换机的动作，说明 802.1Q 标签何时加上和剥掉，并写出跨子网时 IP 与 MAC 的变化。',
          },
          {
            key: 'points',
            label: '要点',
            children: 'MAC 地址 48 位；以太网最短帧 64 字节；交换机学习源地址；未知单播和广播泛洪；不同 VLAN 需要三层设备；跨子网时 MAC 逐跳改变。',
          },
          { key: 'courseware', label: '对应课件', children: lecture?.courseware },
        ]}
      />

      <Alert
        type="info"
        showIcon
        title="了解，非考试重点"
        description="大纲不考以太网发展历史、生成树协议、PPP 和 PPPoE。帧格式如果出现在题目中会给出字段。这些内容课件里有，页面保留说明，但不作为考试重点。"
      />

      <Lecture18Demo onState={setDemoState} />

      <Collapse
        items={[
          {
            key: 'eth',
            label: '以太网帧与服务',
            children: (
              <Paragraph>
                前导码 8 字节，前 7 字节用于时钟同步，第 8 字节 10101011 用于定界。目的地址和源地址各 6 字节，数据 46 到 1500 字节，不足 46 字节则填充。CRC 校验失败的帧直接丢弃，以太网不重传。服务是无连接、不可靠的。万兆及以上只支持全双工，不再使用 CSMA/CD。以太网发展历史了解，非考试重点。
              </Paragraph>
            ),
          },
          {
            key: 'vlan',
            label: 'VLAN 的划分方式',
            children: (
              <Paragraph>
                可以按端口、MAC 地址、协议或子网划分 VLAN。每个 VLAN 是单独的广播域。基于端口的划分最常见。跨交换机时使用 trunk 和 802.1Q。
              </Paragraph>
            ),
          },
          {
            key: 'other',
            label: '生成树、PPP 与 PPPoE',
            children: (
              <Paragraph>
                生成树选出根桥、根端口和指定端口，形成无环树。PPP 提供成帧、CRC 检错和链路监测，不提供纠错、流量控制和可靠传输。PPPoE 在以太网上提供 PPP 会话。这三项都是了解，非考试重点。
              </Paragraph>
            ),
          },
        ]}
      />

      <Space wrap>
        <Tag color="blue">当前演示状态 {demoState}</Tag>
        <Link to="/practice/18">
          <Button>本讲练习入口</Button>
        </Link>
      </Space>

      <PracticePanel questions={questions} demoState={demoState} />
    </div>
  )
}
