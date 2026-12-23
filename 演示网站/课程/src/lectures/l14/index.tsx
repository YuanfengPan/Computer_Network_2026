import { useCallback, useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import { Practice } from './Practice'
import { questions } from './questions'
import { RoutingDemo } from './RoutingDemo'

const { Paragraph, Title, Text } = Typography

export default function Lecture14Page() {
  const lecture = lectureById('14')
  const [demoState, setDemoState] = useState('l14-dv-running')
  const onState = useCallback((state: string) => setDemoState(state), [])

  useEffect(() => {
    rememberLecture('14')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            14 {lecture?.title ?? '第四讲（3）路由技术'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '掌握距离向量与链路状态算法，并能说明 BGP 通告与策略、广播组播选播的基本步骤。' },
            { key: 'points', label: '要点', children: '网络抽象为图。好消息传播快，坏消息可能无穷计数。层次路由把网络分成自治系统。' },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Alert
          type="info"
          showIcon
          title="大纲提示"
          description="距离向量与链路状态考算法。RIP 与 OSPF 协议本身不要求。组播只要求基本步骤，生成树算法不考。"
        />
        <Collapse
          items={[
            {
              key: 'bcast',
              label: '广播、组播与选播',
              children: (
                <Paragraph>
                  广播可用逐一目的发送、泛洪、受控泛洪或生成树。无控制泛洪会形成广播风暴。组播要求组成员收到一份拷贝。选播把分组交给最近的一个组成员。
                </Paragraph>
              ),
            },
            {
              key: 'igp',
              label: 'RIP 与 OSPF 协议细节',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>
                    课件介绍 RIP 每 30 秒交换距离向量，以及 OSPF 的区域、LSA 和邻居状态。考试掌握距离向量与链路状态算法，不要求这些协议本身。
                  </Paragraph>
                </Space>
              ),
            },
            {
              key: 'tree',
              label: '组播生成树算法',
              children: (
                <Space orientation="vertical">
                  <Tag>了解，非考试重点</Tag>
                  <Paragraph>组播可以使用源点树或核心树。大纲只要求组播基本步骤，生成树算法不考。</Paragraph>
                </Space>
              ),
            },
          ]}
        />
        <RoutingDemo onState={onState} />
        <Practice
          questions={questions}
          demoState={demoState}
          demoHint="距离向量收敛后为 l14-dv-converged；无穷计数后为 l14-count；毒性逆转后为 l14-poison；Dijkstra 结束后为 l14-dijkstra-done。"
        />
        <Space wrap>
          <Link to="/practice/14">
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
