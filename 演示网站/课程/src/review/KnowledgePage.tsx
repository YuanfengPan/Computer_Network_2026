import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function KnowledgePage() {
  return (
    <UnfinishedPage
      title="知识清单导读"
      kindLabel="复习"
      unfinishedText="复习页面尚未完成。21 份知识清单导读还没有写入本站。"
      extraLinks={[{ to: '/review', label: '返回复习总览' }]}
    />
  )
}
