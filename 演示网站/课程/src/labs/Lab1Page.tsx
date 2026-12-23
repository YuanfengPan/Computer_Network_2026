import { Alert, Descriptions, List, Typography } from 'antd'
import { LabChrome } from './LabChrome'

const { Paragraph } = Typography

const LAYERS = [
  { y: 28, name: '应用层', detail: 'myFTP 客户与服务器', fill: '#d6e8f8' },
  { y: 88, name: 'Socket API', detail: '创建、连接、读写套接字', fill: '#e8f1fa' },
  { y: 148, name: '传输层 TCP', detail: '可靠有序字节流，本实验用这一层', fill: '#dcefe0' },
  { y: 208, name: '网络层 IP', detail: '主机到主机，应用不填 IP 首部', fill: '#f4efe2' },
  { y: 268, name: '链路层与物理层', detail: '操作系统和网卡完成', fill: '#f3f4f6' },
]

export default function Lab1Page() {
  return (
    <LabChrome
      title="Lab 1"
      courseware="课程资料/02-实验/Tutorial_1_CMAKE与Git.pptx"
      extraLinks={[
        { to: '/labs/socket', label: 'Socket 实验' },
        { to: '/lectures/06', label: '第 06 讲' },
        { to: '/lectures/07', label: '第 07 讲 基本概念与 UDP' },
        { to: '/labs', label: '返回实验总览' },
      ]}
    >
      <Alert
        type="warning"
        showIcon
        title="本页不提供可提交的完整实现"
        description="这里只说明 Lab 1 要做什么，以及 myFTP 在协议栈中的位置。命令格式、本地测试和提交步骤以课程实践主页和 Lab 1 文档为准。请自己设计程序，不要把本站文字当成可抄的源码。"
      />
      <Paragraph>
        Lab 1 是本学期第一个计分实验，占平时成绩的 15%。Tutorial 写明任务：在 TCP
        协议的基础上实现一个简单的应用层协议 myFTP。截止日期是 2026-10-25 周日 23:59:59。如何在本地测试、如何编译，见
        Lab 1 文档第 3.3 节；提交方式在 xlab 配置完成后另行通知。课程实践主页是 https://edu.n2sys.cn 。
      </Paragraph>
      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          { key: 'lang', label: '语言', children: '必须用 C/C++。每个 Lab 大约 1000 行以内。' },
          { key: 'score', label: '成绩', children: '以助教在 Lab 平台的评测为准。DDL 前提交多个版本时，只采用最后一次。' },
          { key: 'late', label: '迟交', children: 'DDL 后每超出 1 小时，扣除实际得分的 1%。' },
          {
            key: 'ai',
            label: 'AI 与抄袭',
            children:
              '允许 vibe coding，但需附完整 session 记录。严禁抄袭；修改函数名、变量名也属于抄袭。不要直接使用往年或网上的代码。',
          },
          {
            key: 'pack',
            label: '现有材料',
            children: '仓库中的 Lab0-1.zip 只有 CMake 与 Git 练习，没有 myFTP 源码框架。',
          },
        ]}
      />
      <Typography.Title level={3}>myFTP 在协议栈中的位置</Typography.Title>
      <Paragraph>
        第 06 讲把 Socket 画在应用进程和传输层之间。Lab 1 的程序运行在应用层：它规定客户和服务器如何交换文件传输请求与数据。这些字节交给
        TCP。TCP 提供可靠字节流，但不保留应用报文边界，因此应用层协议要自己约定一条消息从哪里开始、到哪里结束。UDP
        的数据报边界和 Lab 1 的要求不同，本实验按 Tutorial 使用 TCP。
      </Paragraph>
      <div className="lab-stack">
        <svg viewBox="0 0 720 356" role="img" aria-label="myFTP 在协议栈中的位置">
          <rect x="0" y="0" width="720" height="356" fill="#fbfdff" />
          <text x="20" y="20" fontSize="14" fill="#0f3d68">
            客户主机
          </text>
          <text x="400" y="20" fontSize="14" fill="#0f3d68">
            服务器主机
          </text>
          {LAYERS.map((layer) => (
            <g key={layer.name}>
              <rect x="20" y={layer.y} width="300" height="50" rx="6" fill={layer.fill} stroke="#8aa0b5" />
              <rect x="400" y={layer.y} width="300" height="50" rx="6" fill={layer.fill} stroke="#8aa0b5" />
              <text x="32" y={layer.y + 22} fontSize="14" fill="#16324f">
                {layer.name}
              </text>
              <text x="412" y={layer.y + 22} fontSize="14" fill="#16324f">
                {layer.name}
              </text>
              <text x="32" y={layer.y + 40} fontSize="12" fill="#3d5a73">
                {layer.detail}
              </text>
              <text x="412" y={layer.y + 40} fontSize="12" fill="#3d5a73">
                {layer.detail}
              </text>
            </g>
          ))}
          <text x="360" y="158" fontSize="13" fill="#0f3d68" textAnchor="middle">
            TCP 连接
          </text>
          <line x1="320" y1="172" x2="400" y2="172" stroke="#0f3d68" strokeWidth="2" />
          <text x="20" y="342" fontSize="12" fill="#4a6278">
            应用只通过 Socket 使用 TCP。下面各层由协议栈继续封装。
          </text>
        </svg>
      </div>
      <List
        bordered
        header="做题时可以先问自己的问题"
        dataSource={[
          '服务器监听哪个端口，客户如何 connect 到这个端口？这些调用属于 Socket，不属于 myFTP 报文本身。',
          '一次 TCP 读取可能只拿到半条应用消息，也可能一次拿到多条。程序怎样根据自己的协议格式拼出完整消息？',
          '文件字节走同一条 TCP 连接，还是另有安排？以 Lab 1 文档的规定为准，不要套用课件里“了解、非考试重点”的 FTP 双连接细节来代替实验文档。',
          '出错时向对方返回什么，由 myFTP 的应用层约定决定；TCP 只负责把字节送到。',
        ]}
        renderItem={(item) => <List.Item>{item}</List.Item>}
      />
    </LabChrome>
  )
}
