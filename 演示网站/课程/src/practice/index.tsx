import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function PracticeOverview() {
  return (
    <UnfinishedPage
      title="练习中心"
      kindLabel="练习"
      unfinishedText="练习页面尚未完成。按讲次练习、大纲重点和错题本还没有接入。本页不会展示题目或答案。"
      extraLinks={[
        { to: '/practice/01', label: '第 01 讲练习' },
        { to: '/practice/exam', label: '期末模拟卷' },
      ]}
    />
  )
}
