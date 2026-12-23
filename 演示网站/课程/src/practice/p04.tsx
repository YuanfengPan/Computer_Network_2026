import { lectureById } from '../app/catalog'
import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function Practice04Page() {
  const lecture = lectureById('04')
  return (
    <UnfinishedPage
      title={`${lecture?.id ?? '04'} 练习`}
      kindLabel="练习"
      courseware={lecture?.courseware}
      unfinishedText="本讲练习尚未完成。题目还没有写入，本页不会展示题目或答案。"
      extraLinks={[
        { to: lecture?.path ?? '/lectures/04', label: '返回本讲' },
        { to: '/practice', label: '返回练习中心' },
      ]}
    />
  )
}
