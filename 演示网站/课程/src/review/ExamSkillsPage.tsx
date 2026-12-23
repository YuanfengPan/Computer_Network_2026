import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function ExamSkillsPage() {
  return (
    <UnfinishedPage
      title="答题写法"
      kindLabel="复习"
      courseware="课程资料/01-课件/考试答题注意事项.pptx"
      unfinishedText="复习页面尚未完成。本页尚未写入第 21 讲的答题写法。"
      extraLinks={[
        { to: '/lectures/21', label: '第 21 讲' },
        { to: '/review', label: '返回复习总览' },
      ]}
    />
  )
}
