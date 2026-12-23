import { Alert, List, Timeline, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { LabChrome } from './LabChrome'

const { Paragraph, Text } = Typography

const PATH = [
  {
    title: 'CMake 与 Git',
    to: '/labs/cmake-git',
    detail: '先看 make、CMake、Ninja，以及 Git 的提交、同步和分支合并。',
  },
  {
    title: 'Lab 0',
    to: '/labs/lab0',
    detail: '不计分。用 Lab0-1.zip 里的 hello0–hello3 和示例 Git 仓库熟悉环境。',
  },
  {
    title: 'Socket 实验',
    to: '/labs/socket',
    detail: '对照第 06 讲，分清 UDP 与 TCP 的调用顺序，为 Lab 1 准备套接字。',
  },
  {
    title: 'Lab 1',
    to: '/labs/lab1',
    detail: '在 TCP 上实现简单应用层协议 myFTP。本站只说明任务和它在协议栈中的位置。',
  },
]

export default function LabsOverview() {
  return (
    <LabChrome
      title="实验总览"
      extraLinks={[
        { to: '/labs/cmake-git', label: 'CMake 与 Git' },
        { to: '/labs/lab0', label: 'Lab 0' },
        { to: '/labs/socket', label: 'Socket 实验' },
        { to: '/labs/lab1', label: 'Lab 1' },
      ]}
    >
      <Paragraph>
        实验区按辅导材料的顺序排列：先会构建和版本管理，再完成不计分的 Lab 0，然后用 Socket
        写网络程序，最后进入 Lab 1。平时成绩里 Lab 1 到 Lab 4 各占 15%；Lab 0 不计分。
      </Paragraph>
      <Alert
        type="info"
        showIcon
        title="编程与提交约定"
        description="课程介绍写明：Lab 必须用 C/C++，每个实验大约 1000 行以内。允许 vibe coding，但要附完整 session 记录。严禁抄袭。Lab 1 的截止日期以 Tutorial 原文为准：2026-10-25 周日 23:59:59。"
      />
      <Timeline
        items={PATH.map((item, index) => ({
          title: `第 ${index + 1} 步`,
          content: (
            <span>
              <Link to={item.to}>{item.title}</Link>
              <Text type="secondary"> — {item.detail}</Text>
            </span>
          ),
        }))}
      />
      <List
        header="本区页面"
        bordered
        dataSource={PATH}
        renderItem={(item) => (
          <List.Item>
            <List.Item.Meta title={<Link to={item.to}>{item.title}</Link>} description={item.detail} />
          </List.Item>
        )}
      />
    </LabChrome>
  )
}
