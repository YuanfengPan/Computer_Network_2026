import { useCallback, useEffect, useState } from 'react'
import { Alert, Anchor, Checkbox, Collapse, Descriptions, List, Space, Tag, Timeline, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { rememberLecture } from '../../shared/progress'
import { CredentialChainDemo } from './CredentialChainDemo'
import { InternetGrowthDemo } from './InternetGrowthDemo'
import { QuestionPanel } from './QuestionPanel'
import { lecture01Questions } from './questions'

const { Paragraph, Title, Text } = Typography

const RULES = [
  '平时 60%：Lab 1–4 每次 15%；期末闭卷 40%。',
  'Lab 必须用 C/C++，每个约 1000 行以内；Lab0 不计分。',
  '严禁抄袭。允许 vibe coding，但需附完整 session 记录。',
  'DDL 后每超出 1 小时，扣除实际得分 1%。',
  '答疑优先 Piazza，其次微信群，再次私信助教；提问请实名。',
]

export default function Lecture01Page() {
  const [checked, setChecked] = useState<string[]>([])
  const [internetState, setInternetState] = useState({ id: 'internet-growing', hint: '尚未播放节点扩展动画' })
  const [credState, setCredState] = useState({ id: 'cred-idle', hint: '尚未播放撞库动画' })

  useEffect(() => {
    rememberLecture('01')
  }, [])

  const onInternet = useCallback((id: string, hint: string) => {
    setInternetState({ id, hint })
  }, [])
  const onCred = useCallback((id: string, hint: string) => {
    setCredState({ id, hint })
  }, [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次 01</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            第一讲（1）课程介绍
          </Title>
          <Paragraph>
            本讲说明课程目标、考核与实验规定，并回顾计算机网络如何从少数节点扩展为今天的互联网，以及当前的安全与治理问题。
          </Paragraph>
        </div>

        <Anchor
          affix={false}
          items={[
            { key: 'goal', href: '#goal', title: '目标与规定' },
            { key: 'history', href: '#history', title: '历史动画' },
            { key: 'security', href: '#security', title: '安全过程' },
            { key: 'practice', href: '#practice', title: '本讲练习' },
          ]}
        />

        <section id="goal">
          <Title level={3}>学习目标</Title>
          <Descriptions
            bordered
            size="small"
            column={1}
            items={[
              { key: '1', label: '概念', children: '掌握计算机网络的基本概念，以及以 TCP/IP 为核心的 Internet。' },
              { key: '2', label: '设计', children: '掌握一些基本设计方法，并通过实验理解协议实现。' },
              { key: '3', label: '课件', children: '课程资料/01-课件/第一讲_(1) 课程介绍.pptx' },
              { key: '4', label: '阅读', children: '教材 1.7；补充阅读 Brief History of the Internet。' },
            ]}
          />
          <Alert
            style={{ marginTop: 12 }}
            type="info"
            showIcon
            title="Internet 与 internet"
            description="Internet（因特网）特指遵循 TCP/IP、用路由器互联、覆盖全球的特定互连网。internet（互连网）泛指由多个不同类型计算机网络互联而成的网络，可以使用 TCP/IP 以外的协议。二者都是“网络的网络”。"
          />
        </section>

        <section>
          <Title level={3}>课程规定清单</Title>
          <Paragraph>课程规定用清单核对即可，不必做成协议仿真。勾选表示你已经读过该项。</Paragraph>
          <List
            bordered
            dataSource={RULES}
            renderItem={(item) => (
              <List.Item>
                <Checkbox
                  checked={checked.includes(item)}
                  onChange={(event) =>
                    setChecked((prev) => (event.target.checked ? [...prev, item] : prev.filter((entry) => entry !== item)))
                  }
                >
                  {item}
                </Checkbox>
              </List.Item>
            )}
          />
        </section>

        <section id="history">
          <Title level={3}>发展历史</Title>
          <Timeline
            items={[
              { children: '1969 年 ARPANET 诞生，最初节点 UCLA、SRI、UCSB、Utah。' },
              { children: '70 年代发展网络互联；1983 年 ARPANET 采用 TCP/IP。' },
              { children: '1990 年 ARPANET 退役；90 年代 WWW 带来爆炸式增长。' },
              { children: '我国 1987 年发出第一封电子邮件，1994 年 64K 专线全功能接入。' },
            ]}
          />
          <Paragraph>
            Paul Baran 提出分布式架构与分组交换。早期三大标志技术见课件第 23 页。下面的动画让节点和链路随年份出现，年份时钟在播放时连续前进。
          </Paragraph>
          <InternetGrowthDemo onStateChange={onInternet} />
        </section>

        <section id="security">
          <Title level={3}>安全威胁与当前问题</Title>
          <Collapse
            items={[
              {
                key: 'malware',
                label: '病毒与蠕虫',
                children: '病毒需要用户交互才能不断传播，例如打开含可执行代码的邮件附件。蠕虫无需用户明显交互即可运行和传播，并扫描有漏洞的主机。',
              },
              {
                key: 'dos',
                label: '拒绝服务与监听',
                children: '拒绝服务用大量虚假流量占用资源。后门绕过安全控制获取访问权；网络监听截获传输中的信息。',
              },
              {
                key: 'gray',
                label: '管理困难与 Gray Failure',
                children: '设备数量庞大、功能复杂、难以复现。Gray Failure 例如间歇性或随机丢失数据、性能下降。',
              },
              {
                key: 'growth',
                label: '带宽与需求',
                children: '尼尔森定律：网络连接速度每年约增长 50%，低于摩尔定律。需求增长更快，海量数据传输甚至会用卡车运送存储设备。',
              },
            ]}
          />
          <div style={{ marginTop: 16 }}>
            <CredentialChainDemo onStateChange={onCred} />
          </div>
        </section>

        <section>
          <Title level={3}>标准化与会议</Title>
          <Paragraph>
            ISO 提出 OSI 七层参考模型。IETF 实际制定互联网协议标准，IAB 下设 IRTF 与 IETF。国内有中国通信标准化协会 CCSA。网络领域会议包括 ACM SIGCOMM、USENIX NSDI。
          </Paragraph>
          <Space wrap>
            <Tag>ISO / OSI</Tag>
            <Tag>IETF</Tag>
            <Tag>CCSA</Tag>
            <Tag>SIGCOMM</Tag>
          </Space>
        </section>

        <section id="practice">
          <Title level={3}>本讲练习</Title>
          <Paragraph>
            共 8 题。其中读图题要先操作上方动画。练习中心的 <Link to="/practice/01">/practice/01</Link> 仍由后续切片接入；本页已经可以作答和核对。
          </Paragraph>
          <QuestionPanel
            questions={lecture01Questions}
            resolveStateId={(boundState) => (boundState.startsWith('cred-') ? credState.id : internetState.id)}
            stateHint={`节点扩展：${internetState.hint}（${internetState.id}）。撞库过程：${credState.hint}（${credState.id}）。`}
          />
        </section>
      </Space>
    </div>
  )
}
