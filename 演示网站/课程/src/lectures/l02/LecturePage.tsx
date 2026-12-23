import { useCallback, useEffect, useState } from 'react'
import { Alert, Collapse, Descriptions, Segmented, Space, Table, Tag, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { rememberLecture } from '../../shared/progress'
import { EncapsulationDemo } from './EncapsulationDemo'
import { QuestionPanel } from './QuestionPanel'
import { SwitchingDemo } from './SwitchingDemo'
import { lecture02Questions } from './questions'

const { Paragraph, Title, Text } = Typography

export default function Lecture02Page() {
  const [switchState, setSwitchState] = useState({ id: 'sf-running', hint: '尚未播放交换演示' })
  const [encapState, setEncapState] = useState({ id: 'encap-app', hint: '尚未播放封装演示' })
  const [layerView, setLayerView] = useState<'osi' | 'tcp'>('tcp')

  useEffect(() => {
    rememberLecture('02')
  }, [])

  const onSwitch = useCallback((id: string, hint: string) => setSwitchState({ id, hint }), [])
  const onEncap = useCallback((id: string, hint: string) => setEncapState({ id, hint }), [])

  return (
    <div className="course-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次 02</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            第一讲（2）网络基础知识
          </Title>
          <Paragraph>
            本讲讨论网络由哪些部分构成、分组交换与电路交换、时延等性能指标、协议与封装，以及本课程采用的分层模型。
          </Paragraph>
        </div>

        <Descriptions
          bordered
          size="small"
          column={1}
          items={[
            { key: 'goal', label: '学习目标', children: '说清边缘、接入、核心，比较两种交换方式，计算发送时延，并按层说明封装。' },
            { key: 'courseware', label: '对应课件', children: '课程资料/01-课件/第一讲_(2) 网络基础知识.pptx' },
            { key: 'read', label: '阅读', children: '教材 1.1–1.5。接入网物理介质细节按大纲属于了解，非考试重点。' },
          ]}
        />

        <Alert
          type="info"
          showIcon
          title="网络的两大功能"
          description="路由是全局操作，计算通往目标主机的路径，结果放在路由表里。转发是本地操作，每个结点按目的地址把数据交给下一跳。"
        />

        <section>
          <Title level={3}>构成与接入</Title>
          <Collapse
            items={[
              {
                key: 'edge',
                label: '边缘、接入与核心',
                children: '端系统位于互联网边缘。接入网把主机连到边缘路由器。网络核心是路由器和链路构成的网状网，关键技术是分组交换。',
              },
              {
                key: 'isp',
                label: 'ISP 层级',
                children: '端系统经 Access ISP 接入。其上有区域 ISP、全局或 Tier-1 ISP，以及 IXP。内容提供商也可以组建自己的网络。',
              },
              {
                key: 'media',
                label: '了解，非考试重点：物理介质与接入细节',
                children: '双绞线、同轴电缆、光纤、无线电，以及 DSL、HFC、FTTH、WLAN 等，课件有介绍。期末大纲写明接入网物理介质细节不考，这里只保留对照。',
              },
            ]}
          />
        </section>

        <section>
          <Title level={3}>分组交换与电路交换</Title>
          <Paragraph>
            分组交换把消息拆成分组，按存储转发逐跳传送，并支持统计多路复用。电路交换先建立连接并预留资源。可改链路速率和跳数，观察发送时延、传播时延和排队如何变化。
          </Paragraph>
          <SwitchingDemo onStateChange={onSwitch} />
        </section>

        <section>
          <Title level={3}>性能、协议与分层</Title>
          <Paragraph>
            总时延 = 处理时延 + 排队时延 + 传输时延 + 传播时延。协议规定语法、语义和时序，并以首部封装数据。本课程以 TCP/IP 为基础，也区分链路层与物理层。协议是水平的，接口是垂直的。
          </Paragraph>
          <Segmented
            value={layerView}
            onChange={(value) => setLayerView(value as 'osi' | 'tcp')}
            options={[
              { label: '本课程 TCP/IP', value: 'tcp' },
              { label: 'OSI 七层', value: 'osi' },
            ]}
          />
          <Table
            style={{ marginTop: 12 }}
            size="small"
            pagination={false}
            rowKey="layer"
            dataSource={
              layerView === 'tcp'
                ? [
                    { layer: '应用层', entity: '应用程序', example: 'HTTP、DNS' },
                    { layer: '传输层', entity: '套接字', example: 'TCP、UDP' },
                    { layer: '网络层', entity: '主机', example: 'IP' },
                    { layer: '链路层', entity: '网卡', example: '以太网、WiFi' },
                    { layer: '物理层', entity: '比特', example: '光纤、无线电' },
                  ]
                : [
                    { layer: '应用层', entity: '应用程序', example: '网络服务调用' },
                    { layer: '表示层', entity: '数据表示', example: '语法与语义' },
                    { layer: '会话层', entity: '会话', example: '建立与同步' },
                    { layer: '传输层', entity: '进程', example: '端到端传输' },
                    { layer: '网络层', entity: '主机', example: '路由与转发' },
                    { layer: '数据链路层', entity: '相邻结点', example: '成帧与差错检测' },
                    { layer: '物理层', entity: '比特', example: '信号与介质' },
                  ]
            }
            columns={[
              { title: '层次', dataIndex: 'layer' },
              { title: '实体', dataIndex: 'entity' },
              { title: '例子', dataIndex: 'example' },
            ]}
          />
          <div style={{ marginTop: 16 }}>
            <EncapsulationDemo onStateChange={onEncap} />
          </div>
          <Space wrap style={{ marginTop: 12 }}>
            <Tag>端系统实现所有分层</Tag>
            <Tag>交换机：物理层与链路层</Tag>
            <Tag>路由器：到网络层</Tag>
          </Space>
        </section>

        <section>
          <Title level={3}>本讲练习</Title>
          <Paragraph>
            共 12 题，其中读图题要先操作演示。练习中心的 <Link to="/practice/02">/practice/02</Link> 仍由后续切片接入；本页已经可以作答和核对。
          </Paragraph>
          <QuestionPanel
            questions={lecture02Questions}
            resolveStateId={(boundState) => (boundState.startsWith('encap-') ? encapState.id : switchState.id)}
            stateHint={`交换演示：${switchState.hint}（${switchState.id}）。封装演示：${encapState.hint}（${encapState.id}）。`}
          />
        </section>
      </Space>
    </div>
  )
}
