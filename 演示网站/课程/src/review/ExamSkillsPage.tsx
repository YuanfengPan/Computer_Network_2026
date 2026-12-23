import { Alert, Descriptions, Steps, Timeline, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { ReviewHeader, ReviewLinks } from './ReviewChrome'
import './review.css'

const { Paragraph, Text } = Typography

export default function ExamSkillsPage() {
  return (
    <div className="review-page course-page">
      <ReviewHeader title="答题写法" source="课程资料/01-课件/考试答题注意事项.pptx" />
      <Paragraph>
        这一页按第 21 讲整理写法，不另出一套协议。讲次正文见 <Link to="/lectures/21">第 21 讲</Link>。
      </Paragraph>
      <Alert
        type="warning"
        showIcon
        title="知识点可能重复考，但原题绝对不考"
        description="课件末尾的 Lab 3、Lab 4 和 MOOC 截止日期写作 2025 年 1 月，是该课件原文里的旧学期记录，不是 2026 年实验安排。"
        style={{ marginBottom: 16 }}
      />
      <Steps
        direction="vertical"
        current={-1}
        items={[
          {
            title: '名词解释',
            description: '言简意赅。每个名词用一句话写出最核心的意思。',
          },
          {
            title: '问答和计算',
            description: '有部分分。把步骤写出来，不要只给最后一句。',
          },
          {
            title: '证明题',
            description: '逻辑推理完整。关键步骤出现且逻辑通顺，即可得到该步骤的分数。',
          },
        ]}
      />
      <Typography.Title level={4}>名词解释的得分要求</Typography.Title>
      <Paragraph>课件例子是解释 RTP、RTSP、RTCP。参考口径如下。</Paragraph>
      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          { key: 'rtp', label: 'RTP', children: '多媒体数据传输协议' },
          { key: 'rtsp', label: 'RTSP', children: '多媒体播放状态控制协议，如暂停、继续、后退' },
          { key: 'rtcp', label: 'RTCP', children: '多媒体数据传输控制协议，做服务质量监控、媒体同步等' },
        ]}
      />
      <ol>
        <li>点名多媒体。</li>
        <li>写出每个协议的核心功能。</li>
        <li>没有错误地添油加醋。</li>
      </ol>
      <Typography.Title level={4}>问答和计算：把准备步骤写全</Typography.Title>
      <Paragraph>
        课件例子：新进入网络的无线主机在发送用户数据前，要写清准备工作、目的和消息。广播要显式指出。参考步骤如下。
      </Paragraph>
      <Timeline
        items={[
          {
            children: '连接 AP。主动关联或被动关联都可以。',
          },
          {
            children: '获取 IP 地址。过程写 DHCP 四步。',
          },
          {
            children: '获取网关 MAC 地址。过程写 ARP 步骤。',
          },
        ]}
      />
      <Typography.Title level={4}>证明题：窗口均为 3，序号 0 到 3</Typography.Title>
      <Paragraph>
        题目问回退 N 与选择重传在这个序号范围是否可行。可行要说明理由；不可行要举反例，并提出改进。课件给分共
        15 分。
      </Paragraph>
      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          { key: 'gbn', label: 'GBN 可行', children: '2 分' },
          { key: 'sr', label: 'SR 不可行', children: '2 分' },
          { key: 'proof', label: 'GBN 可行证明', children: '4 分' },
          { key: 'counter', label: 'SR 给出反例', children: '4 分' },
          { key: 'fix', label: 'SR 改进方案', children: '3 分' },
        ]}
      />
      <Paragraph>
        课件证明口径：GBN 只需序号数量比窗口大小大 1。最坏情况下，接收窗口与发送窗口可以对应完全不同的报文。GBN
        不缓存乱序报文，超时会重传窗口内全部报文，因此只要重传序号与接收方当前期望序号不同即可。4 个序号满足窗口
        3。
      </Paragraph>
      <Paragraph>
        给分点包括：考虑最坏情况；分析 GBN 不缓存乱序并且重传全部未确认报文；得出重传序号与接收方等待序号不同。分析完全正确时，即使没有单独写出性质名称，证明部分仍可拿满
        4 分。
      </Paragraph>
      <Alert
        type="info"
        showIcon
        title="SR 的改进写到课件要求即可"
        description="答题注意事项课件要求给出反例，并提出对序号范围的改进。可靠传输讲义的常规结论是：选择重传的窗口大小不能超过序号空间的一半。知识清单把这一结论写成至少 6 个序号，那是讲义结论，不是第 21 讲幻灯片上的原句。"
      />
      <div style={{ marginTop: 16 }}>
        <Text type="secondary">对照阅读</Text>
        <div style={{ marginTop: 8 }}>
          <ReviewLinks
            links={[
              { to: '/lectures/21', label: '第 21 讲' },
              { to: '/lectures/08', label: '第 08 讲可靠传输' },
              { to: '/review/2022', label: '2022 考题导读' },
              { to: '/review', label: '返回复习总览' },
            ]}
          />
        </div>
      </div>
    </div>
  )
}
