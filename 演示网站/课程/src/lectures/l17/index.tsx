import { useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import { Lecture17Demo } from './Demo'
import { PracticePanel } from './PracticePanel'
import { questions } from './questions'
import './lecture.css'

const { Paragraph, Title, Text } = Typography

export { questions }

export default function Lecture17Page() {
  const lecture = lectureById('17')
  const [demoState, setDemoState] = useState('l17-stuff-running')

  return (
    <div className="course-page lecture-stack">
      <div>
        <Text type="secondary">讲次</Text>
        <Title level={2} style={{ marginTop: 4 }}>
          17 {lecture?.title ?? '第五讲（1）概述、成帧、差错与访问控制'}
        </Title>
        <Paragraph>
          链路层在相邻结点之间传送帧。本讲看四件事：怎样定界，怎样发现差错，共享信道上怎样决定谁可以发送，以及冲突之后怎样停下来再试。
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
            children: '能说明四种成帧方法，按课件例子做 CRC 模 2 除，并区分 ALOHA、CSMA 与 CSMA/CD 在冲突时的动作。',
          },
          {
            key: 'points',
            label: '要点',
            children: '比特填充在连续 5 个 1 后插入 0；CRC 余数附在数据后；纯 ALOHA 随时可能冲突，时隙 ALOHA 只在时隙起点发送；CSMA/CD 边发边听，冲突后发 Jam 并二进制指数退避。',
          },
          { key: 'courseware', label: '对应课件', children: lecture?.courseware },
        ]}
      />

      <Alert
        type="info"
        showIcon
        title="了解，非考试重点"
        description="大纲不考 RS 编码、基于泊松分布的 ALOHA 效率分析、CSMA/CD 效率分析，以及自适应树协议。物理层编码违例只要求 4B/5B。这些内容课件里有，页面保留讲解，但不作为考试重点。"
      />

      <Lecture17Demo onState={setDemoState} />

      <Collapse
        items={[
          {
            key: 'frame',
            label: '成帧的四种方法',
            children: (
              <Paragraph>
                字节计数法在帧前写入长度，计数字节一旦出错，后面的帧边界会一起错位。字节填充用 FLAG=0x7E，载荷里的 FLAG 或 ESC 前面再加 ESC。比特填充用定界符 01111110，载荷里连续 5 个 1 后插入 0。物理层编码违例使用数据中不会出现的码字；大纲只要求 4B/5B，例如未使用的 00110 可以做定界。
              </Paragraph>
            ),
          },
          {
            key: 'error',
            label: '差错检测与海明距离',
            children: (
              <Paragraph>
                奇偶校验能发现奇数个错误。二维奇偶可以定位并纠正单比特错误。CRC 选定 r+1 位生成多项式，数据后补 r 个 0 再模 2 除。海明距离为 d 的编码可检出 d−1 位错；纠正 d 位错需要距离 2d+1。纠正单比特错满足 (m+r+1) ≤ 2^r。RS 编码了解，非考试重点。
              </Paragraph>
            ),
          },
          {
            key: 'mac',
            label: '访问控制',
            children: (
              <Paragraph>
                信道划分包括 TDMA、FDMA 和 CDMA。随机访问包括 ALOHA、CSMA 和 CSMA/CD。轮流协议包括轮询、令牌、位图和二进制倒计数。以太网第 n 次冲突后，从 0 到 2^n−1 中选 K，等待 512×K 比特时间。泊松 ALOHA 效率、CSMA/CD 效率分析和自适应树均为了解，非考试重点。
              </Paragraph>
            ),
          },
        ]}
      />

      <Space wrap>
        <Tag color="blue">当前演示状态 {demoState}</Tag>
        <Link to="/practice/17">
          <Button>本讲练习入口</Button>
        </Link>
      </Space>

      <PracticePanel questions={questions} demoState={demoState} />
    </div>
  )
}
