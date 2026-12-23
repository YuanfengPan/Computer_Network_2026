import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function Exam2022Page() {
  return (
    <UnfinishedPage
      title="2022 考题导读"
      kindLabel="复习"
      courseware="课程资料/04-往年题/2022考题.pdf"
      unfinishedText="复习页面尚未完成。本页尚未重绘 2022 考题中的图，也尚未写入导读。"
      extraLinks={[{ to: '/review', label: '返回复习总览' }]}
    />
  )
}
