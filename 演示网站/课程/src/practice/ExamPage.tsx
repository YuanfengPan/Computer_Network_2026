import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function PracticeExamPage() {
  return (
    <UnfinishedPage
      title="期末模拟卷"
      kindLabel="练习"
      unfinishedText="练习页面尚未完成。期末模拟卷尚未出题，本页不会展示题目或答案。"
      extraLinks={[{ to: '/practice', label: '返回练习中心' }]}
    />
  )
}
