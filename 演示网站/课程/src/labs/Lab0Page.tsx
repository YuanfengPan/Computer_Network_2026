import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function Lab0Page() {
  return (
    <UnfinishedPage
      title="Lab 0"
      kindLabel="实验"
      courseware="课程资料/02-实验/Lab0-1.zip"
      unfinishedText="实验页面尚未完成。本页尚未写入 Lab 0 与 hello 工程说明。"
      extraLinks={[{ to: '/labs', label: '返回实验总览' }]}
    />
  )
}
