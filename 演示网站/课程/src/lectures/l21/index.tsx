import { useEffect, useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared/progress'
import './lecture.css'
import { PracticePanel } from './PracticePanel'
import { questions21 } from './questions'
import { ScoreDemo } from './ScoreDemo'
import { SeqDemo } from './SeqDemo'
import type { AnswerFocus, ScoreScene } from './scoreModel'
import type { SeqProtocol } from './seqModel'

const { Paragraph, Title, Text } = Typography

export default function Lecture21Page() {
  const lecture = lectureById('21')
  const [scene, setScene] = useState<ScoreScene>('term')
  const [focus, setFocus] = useState<AnswerFocus>('complete')
  const [scoreState, setScoreState] = useState('l21-term-start')
  const [protocol, setProtocol] = useState<SeqProtocol>('gbn')
  const [windowSize, setWindowSize] = useState(3)
  const [seqCount, setSeqCount] = useState(4)
  const [seqState, setSeqState] = useState('l21-seq-start')

  useEffect(() => {
    rememberLecture('21')
  }, [])

  return (
    <div className="course-page l21-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            21 {lecture?.title ?? '考试答题注意事项'}
          </Title>
          <Paragraph>对应课件：{lecture?.courseware ?? '课程资料/01-课件/考试答题注意事项.pptx'}</Paragraph>
        </div>

        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            {
              key: 'goal',
              label: '学习目标',
              children: '按课件要求书写名词解释、步骤题和证明题，并能说明缺步骤与完整推理为什么得分不同。',
            },
            {
              key: 'points',
              label: '要点',
              children: '名词解释一句话写核心意思。问答和计算有部分分。证明题要有完整推理。窗口为 3、序号 0 到 3 时，GBN 可行，SR 不可行。',
            },
            {
              key: 'anim',
              label: '交互动画',
              children: '对照缺步骤答卷和完整推理答卷的给分过程；再改窗口和序号范围，观察 GBN 与 SR 是否可行。',
            },
            { key: 'practice', label: '本讲练习', children: '12 题，其中读图题绑定演示状态。' },
            {
              key: 'courseware',
              label: '对应课件',
              children: lecture?.courseware ?? '课程资料/01-课件/考试答题注意事项.pptx',
            },
          ]}
        />

        <Alert
          type="warning"
          showIcon
          title="原题绝对不考"
          description="课件末尾写明知识点可能重复考，但原题绝对不考。同一页上的 Lab 3、Lab 4 和 MOOC 日期是 2025 年 1 月的旧学期记录，不是 2026 年截止日期。"
        />

        <Collapse
          items={[
            {
              key: 'term',
              label: '名词解释',
              children: (
                <Paragraph>
                  言简意赅。例子是 RTP、RTSP、RTCP：分别是多媒体数据传输协议、多媒体播放状态控制协议、多媒体数据传输控制协议。要写出这些核心功能，不要加入错误内容。
                </Paragraph>
              ),
            },
            {
              key: 'steps',
              label: '问答和计算的部分分',
              children: (
                <Paragraph>
                  无线主机发送用户数据前，要写连接 AP、DHCP 四步和 ARP。主动关联或被动关联都可以。如果消息是广播，要显式指出。
                </Paragraph>
              ),
            },
            {
              key: 'proof',
              label: '证明题',
              children: (
                <Paragraph>
                  逻辑推理要完整。关键步骤出现且逻辑通顺，就可以得到该步骤的分数。GBN 证明看最坏情况，以及不缓存乱序、超时重传全部未确认报文。SR 不可行要给反例，并提出序号范围的改进。可靠传输讲义里“窗口不超过序号空间一半”是讲义结论；本讲幻灯片要求的是反例和改进方向。
                </Paragraph>
              ),
            },
          ]}
        />

        <section>
          <Title level={3}>缺步骤与完整推理</Title>
          <Paragraph className="l21-demo-note">
            左右两份答卷同时给分。切换“当前评阅”后，得分牌飞向对应答卷，这一侧的最终得分也会改变。
          </Paragraph>
          <ScoreDemo scene={scene} focus={focus} onScene={setScene} onFocus={setFocus} onState={setScoreState} />
        </section>

        <section>
          <Title level={3}>GBN 与 SR 的序号范围</Title>
          <Paragraph className="l21-demo-note">
            默认就是课件例子：窗口均为 3，序号 0 到 3。确认丢失后计时器继续走，超时步信道上仍看得到确认痕迹。改窗口或序号个数后，可行结论跟着变。
          </Paragraph>
          <SeqDemo
            protocol={protocol}
            windowSize={windowSize}
            seqCount={seqCount}
            onProtocol={setProtocol}
            onWindowSize={setWindowSize}
            onSeqCount={setSeqCount}
            onState={setSeqState}
          />
        </section>

        <PracticePanel title="本讲练习" questions={questions21} currentStates={[scoreState, seqState]} />

        <Space wrap>
          <Link to={lecture?.practicePath ?? '/practice/21'}>
            <Button>练习中心入口</Button>
          </Link>
          <Link to="/lectures/20">
            <Button>上一讲 综合例子</Button>
          </Link>
          <Link to="/review/exam-skills">
            <Button>复习：答题写法</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
