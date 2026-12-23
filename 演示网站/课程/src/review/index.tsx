import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function ReviewOverview() {
  return (
    <UnfinishedPage
      title="复习总览"
      kindLabel="复习"
      unfinishedText="复习页面尚未完成。大纲、知识清单导读、答题写法和 2022 考题导读还没有写入本站。"
      extraLinks={[
        { to: '/review/syllabus', label: '期末大纲' },
        { to: '/review/knowledge', label: '知识清单导读' },
        { to: '/review/exam-skills', label: '答题写法' },
        { to: '/review/2022', label: '2022 考题导读' },
      ]}
    />
  )
}
