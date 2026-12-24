import { useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Space, Tag, Typography } from 'antd'
import { lectureById } from '../../app/catalog'
import { rememberLecture } from '../../shared'
import { HttpDemo } from './HttpDemo'
import { PracticePanel } from './PracticePanel'
import { lecture03Questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture03Page() {
  const lecture = lectureById('03')
  const [demoState, setDemoState] = useState('l03-http10-running')

  useEffect(() => {
    rememberLecture('03')
  }, [])

  return (
    <div className="course-page course-page-sync">
      <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次 03</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            {lecture?.title ?? '第二讲（1）Web 与 HTTP'}
          </Title>
        </div>
        <Descriptions
          id="goal"
          bordered
          size="small"
          column={1}
          items={[
            {
              key: 'goal',
              label: '学习目标',
              children: '理解应用层 C/S 组织、Web 对象与 URL，以及 HTTP 各版本如何取回同一页面的多个对象。掌握缓存、条件 GET 与 Cookie。',
            },
            {
              key: 'courseware',
              label: '对应课件',
              children: lecture?.courseware,
            },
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
                  <Paragraph>应用层运行在端系统，进程通过套接字收发。TCP 提供面向连接、可靠、有序传输；UDP 无连接、不保证可靠。二者都不提供加密，SSL/TLS 是应用层安全技术。</Paragraph>
                  <Paragraph>HTTP 通常使用 TCP 80 端口，是无状态协议。HTTP/1.0 缺省非持久；HTTP/1.1 缺省持久并支持流水线；HTTP/2 多路复用；HTTP/3 把 TCP 换成 UDP+QUIC。</Paragraph>
                  <Paragraph>请求报文含方法、URL、版本和首部。GET 参数在 URL，POST 参数在实体主体。典型状态码包括 200、301、304、400、404、505。</Paragraph>
                  <Paragraph>代理缓存可降低时延。询问式策略用 If-modified-since，未修改返回 304。Cookie 用 Set-Cookie 分配，后续请求带回。</Paragraph>
                </Space>
              ),
            },
            {
              key: 'notes',
              label: '大纲范围说明',
              children: (
                <Space orientation="vertical">
                  <Alert
                    type="info"
                    showIcon
                    title="了解，非考试重点"
                    description="WWW、Web 对象、URL、静态与动态对象按大纲只需掌握名词意思。HTTP 方法只要求 GET 与 POST，状态码只要求典型状态码。缓存的启发式策略不要求。"
                  />
                  <Paragraph>
                    <Tag color="gold">了解，非考试重点</Tag>
                    启发式缓存使用 Last-Modified 与 Expires，课件指出服务器很难确定 Expires，因而少用。考试向练习以询问式条件 GET 为主。
                  </Paragraph>
                </Space>
              ),
            },
          ]}
        />
        <div id="demo">
          <HttpDemo onState={setDemoState} />
        </div>
        <div id="practice">
          <PracticePanel questions={lecture03Questions} demoState={demoState} />
        </div>
      </Space>
    </div>
  )
}

