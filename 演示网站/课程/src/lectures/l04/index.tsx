import { useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared'
import { DnsMailDemo } from './DnsMailDemo'
import { PracticePanel } from './PracticePanel'
import { lecture04Questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture04Page() {
  const lecture = lectureById('04')
  const [demoState, setDemoState] = useState('l04-iterative-running')

  useEffect(() => {
    rememberLecture('04')
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次 04</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {lecture?.title ?? '第二讲（2）DNS 与电子邮件'}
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
              children: '理解域名层次、名字服务器分工、递归与迭代解析、缓存与 DNSSEC，以及 SMTP 投递和 POP3/IMAP/Webmail 取信。',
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
                  <Paragraph>DNS 是层次、分布式数据库。根服务器知道顶级域服务器，顶级域给出下一步或最终回答，权威服务器保存区数据。区不大于域。</Paragraph>
                  <Paragraph>主机到本地 DNS 一般递归；本地 DNS 之上通常迭代。缓存减少根服务器负荷，典型存放 48 小时。</Paragraph>
                  <Paragraph>DNS 报文分为基础结构、问题和资源记录三部分。几乎所有 DNS 流量基于 UDP 明文，DNSSEC 用签名验证应答。</Paragraph>
                  <Paragraph>邮件由用户代理、邮件服务器和邮箱组成。SMTP 用 TCP 25 推送；取信是拉操作，使用 POP3、IMAP 或 Webmail。</Paragraph>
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
                  description="具体域名与域名管理机构不考。DNS 报文格式只需了解三个部分，每部分具体字段不要求，考试若涉及会给出字段。页面仍保留这些课件内容，相关题目会标明了解。"
                />
              ),
            },
          ]}
        />
        <Paragraph>
          <Tag color="gold">了解，非考试重点</Tag>
          国家顶级域名单、ICANN 与 CNNIC 分工属于课件介绍，练习不把它们标成考试重点。
        </Paragraph>
        <DnsMailDemo onState={setDemoState} />
        <PracticePanel questions={lecture04Questions} demoState={demoState} />
      </Space>
    </div>
  )
}

