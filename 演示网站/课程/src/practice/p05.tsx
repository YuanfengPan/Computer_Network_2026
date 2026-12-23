import { lectureById } from '../app/catalog'
import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function Practice05Page() {
  const lecture = lectureById('05')
  return (
    <UnfinishedPage
      title={`${lecture?.id ?? '05'} 练习`}
      kindLabel="练习"
      courseware={lecture?.courseware}
      unfinishedText="本讲练习尚未完成。题目还没有写入，本页不会展示题目或答案。"
      extraLinks={[
        { to: lecture?.path ?? '/lectures/05', label: '返回本讲' },
        { to: '/practice', label: '返回练习中心' },
      ]}
    />
  )
}
