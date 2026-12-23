import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function Lab1Page() {
  return (
    <UnfinishedPage
      title="Lab 1"
      kindLabel="实验"
      courseware="课程资料/02-实验/Tutorial_1_CMAKE与Git.pptx"
      unfinishedText="实验页面尚未完成。本页尚未写入 Lab 1 的任务说明。"
      extraLinks={[{ to: '/labs', label: '返回实验总览' }]}
    />
  )
}
