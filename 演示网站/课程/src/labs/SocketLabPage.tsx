import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function SocketLabPage() {
  return (
    <UnfinishedPage
      title="Socket 实验"
      kindLabel="实验"
      courseware="课程资料/01-课件/Turorial_1(a)_Socket编程.pptx"
      unfinishedText="实验页面尚未完成。本页尚未接入第 06 讲的 Socket 动画。"
      extraLinks={[
        { to: '/lectures/06', label: '第 06 讲' },
        { to: '/labs', label: '返回实验总览' },
      ]}
    />
  )
}
