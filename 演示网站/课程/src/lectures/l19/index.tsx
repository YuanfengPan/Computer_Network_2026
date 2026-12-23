import { useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { Lecture19Demo } from './Demo'
import { PracticePanel } from './PracticePanel'
import { questions } from './questions'
import './lecture.css'

const { Paragraph, Title, Text } = Typography

export { questions }

export default function Lecture19Page() {
  const lecture = lectureById('19')
  const [demoState, setDemoState] = useState('l19-hidden-running')

  return (
    <div className="course-page lecture-stack">
      <div>
        <Text type="secondary">讲次</Text>
        <Title level={2} style={{ marginTop: 4 }}>
          19 {lecture?.title ?? '第五讲（3）无线网络'}
        </Title>
        <Paragraph>
          无线网络有两件事：在会衰减、会互相听不到的链路上把帧送出去，以及主机移动之后仍然找得到它。802.11 先关联，再用 CSMA/CA；离开归属网络后，间接路由经过归属代理。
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
            children: '能解释隐藏终端和 RTS/CTS，区分被动扫描与主动扫描，并说明间接路由中永久地址和转交地址各自给谁使用。',
          },
          {
            key: 'points',
            label: '要点',
            children: '无线不等于移动；802.11 使用 CSMA/CA；正确收帧后等待 SIFS 再回 ACK；关联前不能发送网络层数据；间接路由由归属代理截获发往永久地址的报文。',
          },
          { key: 'courseware', label: '对应课件', children: lecture?.courseware },
        ]}
      />

      <Alert
        type="info"
        showIcon
        title="了解，非考试重点"
        description="大纲要求无线网络，但不考蓝牙和 LTE QoS。课件中的 802.15 与 LTE QoS 保留为了解内容。"
      />

      <Lecture19Demo onState={setDemoState} />

      <Collapse
        items={[
          {
            key: 'link',
            label: '无线链路与 CDMA',
            children: (
              <Paragraph>
                路径损耗、遮挡、干扰和多径使无线链路更容易出错。信噪比越高越容易正确接收。CDMA 给每个用户一条码片序列，接收方用同一序列做相关解码。课件例子使用 +1 和 −1。
              </Paragraph>
            ),
          },
          {
            key: 'wifi',
            label: '802.11 的其他机制',
            children: (
              <Paragraph>
                BSS 由 AP 和关联主机构成。信道空闲达到 DIFS 才发送整个帧，忙则随机退避，空闲时计时器递减。同一子网内移动时 IP 不变，交换机通过逆向学习更新端口。主机还可以按信噪比调整速率，并在睡眠前告知 AP。
              </Paragraph>
            ),
          },
          {
            key: 'cell',
            label: '蜂窝网与切换',
            children: (
              <Paragraph>
                蜂窝网由小区、基站和移动交换中心组成。2G 组合使用 FDMA 和 TDMA，3G 使用 CDMA。GSM 在同一 MSC 内切换时由旧基站发起。4G 用户数据经隧道传输。LTE QoS 了解，非考试重点。
              </Paragraph>
            ),
          },
        ]}
      />

      <Space wrap>
        <Tag color="blue">当前演示状态 {demoState}</Tag>
        <Link to="/practice/19">
          <Button>本讲练习入口</Button>
        </Link>
      </Space>

      <PracticePanel questions={questions} demoState={demoState} />
    </div>
  )
}
