import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function CmakeGitPage() {
  return (
    <UnfinishedPage
      title="CMake 与 Git"
      kindLabel="实验"
      courseware="课程资料/02-实验/Tutorial_1_CMAKE与Git.pptx"
      unfinishedText="实验页面尚未完成。本页尚未写入 CMake 与 Git 辅导内容。"
      extraLinks={[{ to: '/labs', label: '返回实验总览' }]}
    />
  )
}
