import { useCallback, useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { Practice } from './Practice'
import { questions } from './questions'
import { SdnDemo } from './SdnDemo'

const { Paragraph, Title, Text } = Typography

export default function Lecture15Page() {
  const lecture = lectureById('15')
  const [demoState, setDemoState] = useState('l15-idle')
  const onState = useCallback((state: string) => setDemoState(state), [])

  useEffect(() => {
    rememberLecture('15')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            15 {lecture?.title ?? '第四讲（4）软件定义网络'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '说明 SDN 的两个要点，并能描述流表匹配、Packet-in 和控制器改写流表后的转发变化。' },
            { key: 'points', label: '要点', children: '传统设备把硬件、操作系统和网络应用绑在一起。SDN 让数据平面提供开放接口，控制器掌握全局视角。' },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Alert type="info" showIcon title="大纲提示" description="本讲按大纲覆盖 SDN。OpenFlow 与控制器的过程用于理解流表如何改变转发路径。" />
        <Collapse
          items={[
            {
              key: 'plane',
              label: '南向接口与北向接口',
              children: (
                <Paragraph>
                  控制器通过南向接口与交换机交互，例如 OpenFlow，它使用 TCP。北向接口把网络抽象提供给路由、访问控制和负载均衡等应用。
                </Paragraph>
              ),
            },
            {
              key: 'p4',
              label: 'P4 与 OpenFlow 的差别',
              children: (
                <Paragraph>
                  OpenFlow 的匹配字段和动作固定，也不支持有状态处理。P4 允许自定义解析、匹配动作流水线和报文重组。
                </Paragraph>
              ),
            },
          ]}
        />
        <SdnDemo onState={onState} />
        <Practice
          questions={questions}
          demoState={demoState}
          demoHint="Packet-in 时为 l15-packet-in；流表写入后为 l15-installed；分组按流表发出后为 l15-forwarded；故障改路后为 l15-rerouted。"
        />
        <Space wrap>
          <Link to="/practice/15">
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
