export function clamp01(value: number): number {
  if (value <= 0) return 0
  if (value >= 1) return 1
  return value
}

export function lerp(from: number, to: number, t: number): number {
  return from + (to - from) * clamp01(t)
}

export type AssocMode = 'passive' | 'active'

export function associationSteps(mode: AssocMode): string[] {
  if (mode === 'passive') {
    return ['AP 发送信标帧', '主机发送关联请求', 'AP 回复关联响应']
  }
  return ['主机广播探测请求', 'AP 返回探测响应', '主机发送关联请求', 'AP 回复关联响应']
}

export const MOBILE = {
  permanent: '128.119.40.186',
  coa: '79.129.13.2',
  homeAgent: '128.119.40.7',
}

export function indirectPath(away: boolean): string[] {
  if (!away) return ['通信者', '归属网络中的移动主机']
  return ['通信者', '归属代理', '外部代理', '移动主机']
}
