import { useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared'
import { P2pDemo } from './P2pDemo'
import { PracticePanel } from './PracticePanel'
import { lecture05Questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture05Page() {
  const lecture = lectureById('05')
  const [demoState, setDemoState] = useState('l05-dist-running')

  useEffect(() => {
    rememberLecture('05')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次 05</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {lecture?.title ?? '第二讲（3）其他应用层协议'}
          </Title>
        </div>
        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            {
              key: 'goal',
              label: '学习目标',
              children: '比较 C/S 与 P2P 文件分发，理解 BitTorrent 与 DHT/Chord，并掌握流媒体三种服务模式及 RTP、RTSP、RTCP 的功能。',
            },
            { key: 'courseware', label: '对应课件', children: lecture?.courseware },
          ]}
        />
        <Collapse
          defaultActiveKey={['points']}
          items={[
            {
              key: 'points',
              label: '要点',
              children: (
                <Space orientation="vertical">
                  <Paragraph>P2P 结点可直接连接，可随时加入或退出。C/S 分发时间随 N 线性增长；P2P 的下界还取决于各结点上传带宽之和。</Paragraph>
                  <Paragraph>BitTorrent 用 Tracker 和 torrent，块大小 256Kb，下载时稀缺块优先，并按上传贡献选择伙伴。</Paragraph>
                  <Paragraph>Chord 把哈希值排在圆环上，关键字由顺时针下一个结点负责。加入和退出要改邻居并迁移数据。</Paragraph>
                  <Paragraph>流媒体有点播、直播和实时交互。点播播放本地缓冲；RTP 传数据，RTCP 反馈，RTSP 控制播放。</Paragraph>
                </Space>
              ),
            },
            {
              key: 'notes',
              label: '大纲范围说明',
              children: (
                <Alert
                  type="info"
                  showIcon
                  title="了解，非考试重点"
                  description="流媒体工作过程不要求，但三种服务模式和 RTP、RTSP、RTCP 的功能要掌握。CDN、Telnet、FTP、SNMP 不考。页面保留这些课件内容，相关题目会标明了解。"
                />
              ),
            },
          ]}
        />
        <Paragraph>
          <Tag color="gold">了解，非考试重点</Tag>
          CDN 重定向、Telnet 的 NVT、FTP/TFTP 细节和 SNMP 轮询与陷阱可以阅读，但不作为本讲考试向题目。
        </Paragraph>
        <P2pDemo onState={setDemoState} />
        <PracticePanel questions={lecture05Questions} demoState={demoState} />
      </Space>
    </div>
  )
}

