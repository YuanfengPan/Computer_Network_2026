import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function SyllabusPage() {
  return (
    <UnfinishedPage
      title="期末大纲"
      kindLabel="复习"
      courseware="课程资料/03-大纲通知/期末复习大纲2026.docx"
      unfinishedText="复习页面尚未完成。本页尚未写入考试范围、重点和不考项。"
      extraLinks={[{ to: '/review', label: '返回复习总览' }]}
    />
  )
}
