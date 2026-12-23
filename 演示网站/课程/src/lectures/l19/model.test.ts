import { describe, expect, it } from 'vitest'
import { associationSteps, indirectPath } from './model'

describe('lecture 19 model', () => {
  it('lists passive and active association in slide order', () => {
    expect(associationSteps('passive')).toEqual(['AP 发送信标帧', '主机发送关联请求', 'AP 回复关联响应'])
    expect(associationSteps('active')[0]).toBe('主机广播探测请求')
    expect(associationSteps('active')).toHaveLength(4)
  })

  it('routes through the home agent only after the host leaves', () => {
    expect(indirectPath(false)).toEqual(['通信者', '归属网络中的移动主机'])
    expect(indirectPath(true)).toContain('归属代理')
  })
})
