import { UnfinishedPage } from '../shared/pages/UnfinishedPage'

export default function LabsOverview() {
  return (
    <UnfinishedPage
      title="实验总览"
      kindLabel="实验"
      unfinishedText="实验页面尚未完成。CMake 与 Git、Lab 0、Socket 和 Lab 1 的说明还没有写入本站。"
      extraLinks={[
        { to: '/labs/cmake-git', label: 'CMake 与 Git' },
        { to: '/labs/lab0', label: 'Lab 0' },
        { to: '/labs/socket', label: 'Socket 实验' },
        { to: '/labs/lab1', label: 'Lab 1' },
      ]}
    />
  )
}
