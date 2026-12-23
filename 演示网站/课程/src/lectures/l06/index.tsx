import { useState } from 'react'
import { Alert, Button, Collapse, Descriptions, Space, Steps, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { lectureById } from '../../app/catalog'
import './lecture.css'
import { PracticePanel } from './PracticePanel'
import { questions06 } from './questions'
import { SocketDemo } from './SocketDemo'
import type { SocketFault, SocketMode } from './socketModel'

const { Paragraph, Title, Text } = Typography

export default function Lecture06Page() {
  const lecture = lectureById('06')
  const [mode, setMode] = useState<SocketMode>('udp')
  const [fault, setFault] = useState<SocketFault>('none')
  const [demoState, setDemoState] = useState('l06-start')

  return (
    <div className="course-page l06-page">
      <Space orientation="vertical" size="large" style={{ width: '100%' }}>
        <div>
          <Text type="secondary">讲次</Text>
          <Title level={2} style={{ marginTop: 4 }}>
            06 {lecture?.title ?? 'Tutorial：Socket 编程'}
          </Title>
          <Paragraph>
            对应课件：{lecture?.courseware ?? '课程资料/01-课件/Turorial_1(a)_Socket编程.pptx'}
            。文件名保留原文拼写 Turorial。本讲练习也可以从本页直接作答。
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
              children: '会按课件顺序调用套接字：创建、绑定、UDP 收发，以及 TCP 的监听、连接、接受和读写。',
            },
            {
              key: 'points',
              label: '要点',
              children: '套接字是应用收发网络数据的接口。进程用主机地址加端口标识。UDP 用 sendto/recvfrom；TCP 先建立连接，accept 返回新的连接描述符。',
            },
            {
              key: 'anim',
              label: '交互动画',
              children: 'UDP 与 TCP 回音服务的调用顺序。可切换协议，并注入“服务器不 bind”“未 listen 就连接”或“第二个客户”。',
            },
            {
              key: 'practice',
              label: '本讲练习',
              children: '8 题，其中读图题要先把演示做到指定状态。',
            },
            {
              key: 'courseware',
              label: '对应课件',
              children: lecture?.courseware ?? '课程资料/01-课件/Turorial_1(a)_Socket编程.pptx',
            },
          ]}
        />

        <Alert
          type="info"
          showIcon
          title="样例是回音服务"
          description="客户从键盘读入一行并发送，服务器把收到的数据回送，客户再显示出来。课件样例没有检查 sendto、recvfrom 以及 read、write 的返回值；实际字节数可能小于期望值。"
        />

        <Collapse
          items={[
            {
              key: 'api',
              label: '套接字描述符和地址',
              children: (
                <Paragraph>
                  Socket API 来自 BSD UNIX 4.1。描述符与文件描述符兼容，TCP 连接上可以用 read/write。只读写还不够，还要指明 TCP 或 UDP、本地地址、端口和通信对象。socket() 的 SOCK_STREAM 表示 TCP，SOCK_DGRAM 表示 UDP。地址结构先用 sockaddr_in 填写，调用时再转成 sockaddr。端口和地址按网络字节序保存。
                </Paragraph>
              ),
            },
            {
              key: 'udp',
              label: 'UDP 调用顺序',
              children: (
                <Steps
                  direction="vertical"
                  size="small"
                  current={-1}
                  items={[
                    { title: '服务器 socket、bind', description: '绑定本地 IP 和端口，样例端口 8000。' },
                    { title: '服务器 recvfrom', description: '无连接。收到的消息可以来自不同客户。' },
                    { title: '客户 socket、sendto', description: '客户通常不 bind，sendto 时指定服务器地址。' },
                    { title: '服务器 sendto 回送', description: '用 recvfrom 得到的客户地址回送，然后继续循环。' },
                    { title: '客户 recvfrom、显示、close', description: 'UDP 的 close 只释放套接字资源。' },
                  ]}
                />
              ),
            },
            {
              key: 'tcp',
              label: 'TCP 调用顺序',
              children: (
                <Steps
                  direction="vertical"
                  size="small"
                  current={-1}
                  items={[
                    { title: '服务器 socket、bind、listen', description: 'listen 把套接字变成被动监听，backlog 是队列长度。' },
                    { title: '服务器阻塞在 accept', description: '从已完成连接队列取出一个客户，返回新的描述符。' },
                    { title: '客户 socket、connect', description: 'connect 向服务器发起建立连接。' },
                    { title: '双方 read / write', description: '回音在连接套接字上进行。也可用 send/recv。' },
                    { title: 'close', description: 'TCP 的 close 会向对方发送关闭连接的消息，然后释放资源。' },
                  ]}
                />
              ),
            },
            {
              key: 'compare',
              label: 'bind、listen、accept 的差别',
              children: (
                <Paragraph>
                  bind 声明占用某个端口。listen 要求该端口已经声明占用，并把连接请求放入队列。accept 取出请求，若接受就分配新的描述符。多个连接共用监听端口，系统用源 IP、源端口、目的 IP、目的端口区分。即使监听描述符提前关闭，已经建立的连接也不受影响。
                </Paragraph>
              ),
            },
          ]}
        />

        <section>
          <Title level={3}>交互动画</Title>
          <Paragraph className="l06-demo-note">
            默认先播放 UDP 回音。切换到 TCP 后，调用顺序改成 listen、accept、connect。暂停会冻住当前报文位置。窄屏下画布可左右滑动。
          </Paragraph>
          <SocketDemo
            key={`${mode}-${fault}`}
            mode={mode}
            fault={fault}
            onMode={setMode}
            onFault={setFault}
            onState={setDemoState}
          />
        </section>

        <PracticePanel title="本讲练习" questions={questions06} currentState={demoState} />

        <Space wrap>
          <Link to={lecture?.practicePath ?? '/practice/06'}>
            <Button>练习中心入口</Button>
          </Link>
          <Link to="/labs/socket">
            <Button>Socket 实验页</Button>
          </Link>
          <Link to="/">
            <Button>返回首页</Button>
          </Link>
        </Space>
      </Space>
    </div>
  )
}
