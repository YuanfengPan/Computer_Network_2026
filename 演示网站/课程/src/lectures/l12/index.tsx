import { useCallback, useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { ForwardingDemo } from './ForwardingDemo'
import { Practice } from './Practice'
import { questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture12Page() {
  const lecture = lectureById('12')
  const [demoState, setDemoState] = useState('l12-idle')
  const onState = useCallback((state: string) => setDemoState(state), [])

  useEffect(() => {
    rememberLecture('12')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            12 {lecture?.title ?? '第四讲（1）基本概念与路由器'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '分清转发与路由、数据平面与控制平面，并能按最长前缀匹配和排头阻塞解释一次路由器内部转发。' },
            {
              key: 'points',
              label: '要点',
              children: 'Internet 提供无连接尽力而为的数据报服务。路由器输入端口查转发表，经交换结构送到输出端口。输出端口可用 FIFO、优先级、轮询或加权公平队列调度。',
            },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Alert
          type="info"
          showIcon
          title="大纲提示"
          description="本讲练习以转发、路由、最长前缀匹配、排头阻塞和交换结构为主。ATM 服务模型只作对照，页面标为了解，非考试重点。"
        />
        <Collapse
          items={[
            {
              key: 'planes',
              label: '控制平面如何形成转发表',
              children: (
                <Paragraph>
                  路由器可同时运行多种路由协议，也可只用静态路由和直连路由。路由管理按优先级选出核心路由表，再下发为转发表。直连路由优先级最高，数值为 0。
                </Paragraph>
              ),
            },
            {
              key: 'fabric',
              label: '三种交换结构与输出调度',
              children: (
                <Paragraph>
                  共享内存靠处理器搬运，共享总线一次广播一个带输出端口标签的分组，Crossbar 允许不重叠路径并行。输出队列可以不是 FIFO，调度方式包括先进先出、优先级、轮询和加权公平队列。缓冲溢出时可尾丢弃。
                </Paragraph>
              ),
            },
            {
              key: 'atm',
              label: 'ATM 服务模型',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>
                    课件用 ATM 的 CBR、VBR、ABR、UBR 对照带宽、可靠、顺序和时延保障。大纲写明 ATM 不要求，复习时知道它用来对比 Internet 尽力而为服务即可。
                  </Paragraph>
                </Space>
              ),
            },
          ]}
        />
        <ForwardingDemo onState={onState} />
        <Practice
          questions={questions}
          demoState={demoState}
          demoHint="默认场景可停在 l12-matched 或 l12-forwarded；打开排头阻塞后可停在 l12-hol。"
        />
        <Space wrap>
          <Link to="/practice/12">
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
