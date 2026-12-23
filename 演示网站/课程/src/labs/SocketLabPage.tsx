import { Alert, Button, Descriptions, Space, Steps, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { LabChrome } from './LabChrome'

const { Paragraph } = Typography

export default function SocketLabPage() {
  return (
    <LabChrome
      title="Socket 实验"
      courseware="课程资料/01-课件/Turorial_1(a)_Socket编程.pptx"
      extraLinks={[
        { to: '/lectures/06', label: '打开第 06 讲' },
        { to: '/practice/06', label: '第 06 讲练习' },
        { to: '/labs/lab1', label: '下一页：Lab 1' },
        { to: '/labs', label: '返回实验总览' },
      ]}
    >
      <Paragraph>
        Socket 是程序调用网络收发数据的接口。第 06 讲用回音服务讲解客户程序和服务器程序如何创建套接字。本页是实验区入口：先记住调用顺序，再到第
        06 讲看 UDP 与 TCP 的过程动画。Lab 1 建立在 TCP 套接字之上。
      </Paragraph>
      <Alert
        type="info"
        showIcon
        title="动画在第 06 讲"
        description="UDP 回音和 TCP 回音的调用顺序动画属于第 06 讲。实验区不另做一套套接字动画，避免和讲次页各画一遍。"
      />
      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          {
            key: 'id',
            label: '进程标识',
            children: '只靠主机地址不够。同一主机上有多个进程，还要用端口号。地址是本地 IP 加端口。',
          },
          {
            key: 'type',
            label: 'socket 类型',
            children: 'SOCK_STREAM 表示 TCP 字节流，SOCK_DGRAM 表示 UDP 数据报。',
          },
          {
            key: 'bind',
            label: 'bind',
            children: '通常由服务器调用，占用指定端口。客户程序通常不 bind，由操作系统分配端口。',
          },
          {
            key: 'rw',
            label: '读写',
            children: '套接字描述符与文件描述符兼容。TCP 连接建立后可用 read/write，也可用 send/recv。实际字节数可能小于期望值。',
          },
        ]}
      />
      <div className="lab-nav-grid">
        <div>
          <Typography.Title level={4}>UDP 回音顺序</Typography.Title>
          <Steps
            direction="vertical"
            size="small"
            current={-1}
            items={[
              { title: 'socket', description: '创建数据报套接字' },
              { title: 'bind', description: '服务器绑定本地地址和端口' },
              { title: 'sendto / recvfrom', description: '无连接，直接按地址收发' },
              { title: 'close', description: '释放套接字' },
            ]}
          />
        </div>
        <div>
          <Typography.Title level={4}>TCP 回音顺序</Typography.Title>
          <Steps
            direction="vertical"
            size="small"
            current={-1}
            items={[
              { title: 'socket、bind、listen', description: '服务器进入监听' },
              { title: 'accept', description: '取出一条已完成的连接，得到新描述符' },
              { title: 'connect', description: '客户主动连接' },
              { title: 'read / write', description: '在这条连接上收发，服务器回送原文' },
              { title: 'close', description: '关闭连接套接字' },
            ]}
          />
        </div>
      </div>
      <Paragraph>
        listen 把套接字变为被动监听。accept 从已建立连接的队列取出一个客户，返回用于和该客户交换数据的新描述符；监听描述符继续等待下一个客户。
      </Paragraph>
      <Space wrap>
        <Link to="/lectures/06">
          <Button type="primary">到第 06 讲看调用动画</Button>
        </Link>
      </Space>
    </LabChrome>
  )
}
