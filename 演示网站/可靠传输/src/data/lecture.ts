export const lecture = {
  course: '计算机网络 · 2026 年秋',
  title: '传输层（2）：可靠传输',
  teacher: '黄群',
  overview:
    'TCP 在一对进程之间提供可靠、有序的字节流。底层信道却可能出错、丢包或乱序。本讲从 rdt 1.0 走到 rdt 3.0，再讨论停等效率、流水线、回退 N、选择重传，以及 TCP 如何把这些机制组合起来。',
  goals: [
    '理解不可靠信道上的差错、丢失与乱序',
    '掌握 ARQ：差错检测、反馈、重传',
    '区分停等、回退 N 与选择重传',
    '说明 TCP 的序号、累积确认、超时与快速重传',
  ],
  outline: [
    { id: 'overview', label: '本讲概述' },
    { id: 'channel', label: '不可靠信道' },
    { id: 'rdt10', label: 'rdt 1.0' },
    { id: 'rdt20', label: '停等 rdt 2.0' },
    { id: 'seq', label: '序号与 NAK' },
    { id: 'rdt30', label: '超时重传' },
    { id: 'pipeline', label: '效率与流水线' },
    { id: 'gbn', label: '回退 N' },
    { id: 'sr', label: '选择重传' },
    { id: 'tcp', label: 'TCP 可靠性' },
  ],
}
