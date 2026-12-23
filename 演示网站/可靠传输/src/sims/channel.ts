import { host, scene } from '@/engine/helpers'
import type { Scene, StepResult } from '@/engine/types'
import { scriptedSim } from './scripted'

export type ChannelCase = 'ok' | 'corrupt' | 'loss' | 'reorder'

function base(caption: string, note: string): Scene {
  return scene(
    caption,
    '网络核心：不可靠信道',
    host('源', '发送端', '准备发送', ['待发送：数据包']),
    host('目的', '接收端', '等待到达', ['尚未收到数据']),
    { note },
  )
}

export function createChannelSim(kind: ChannelCase) {
  const initial = base('不可靠信道本身不保证正确、完整、有序。', '可靠传输要在这样的信道上恢复出可用数据。')

  const steps: Record<ChannelCase, StepResult[]> = {
    ok: [
      {
        caption: '数据包顺利到达。仅靠信道本身，并不能保证每次都这样。',
        durationMs: 1400,
        flights: [{ id: 'p1', label: '数据包', kind: 'data', from: 'sender' }],
        log: '数据包从源出发并到达目的。',
        sceneAfter: scene(
          '一次成功交付。',
          '网络核心：不可靠信道',
          host('源', '发送端', '已发出', ['数据包已交给信道']),
          host('目的', '接收端', '收到数据', ['收到完整数据包']),
          { note: '这只是理想情况。' },
        ),
      },
    ],
    corrupt: [
      {
        caption: '外部干扰使比特翻转：001010 变成 001110。',
        durationMs: 1600,
        flights: [{ id: 'p1', label: '001010', kind: 'data', from: 'sender', corrupt: true }],
        log: '发送 001010，到达时变成 001110。',
        sceneAfter: scene(
          '数据损坏。课件假设这类错误能被校验检测出来。',
          '不可靠信道：比特错误',
          host('源', '发送端', '已发出', ['发送 001010']),
          host('目的', '接收端', '检测出错', ['收到 001110', '与原数据不一致']),
          { note: '可靠传输必须发现并处理这种错误。' },
        ),
      },
    ],
    loss: [
      {
        caption: '链路过载时，数据包可能在途中丢失。',
        durationMs: 1600,
        flights: [{ id: 'p1', label: '数据包', kind: 'data', from: 'sender', lost: true }],
        log: '数据包进入信道后丢失，接收端没有收到。',
        sceneAfter: scene(
          '数据丢失。接收端无法交付，发送端若不知情就会永远缺这一份数据。',
          '不可靠信道：数据丢失',
          host('源', '发送端', '已发出', ['数据包已发出']),
          host('目的', '接收端', '仍在等待', ['没有收到任何数据']),
          { note: '丢失是本讲场景 3 的核心问题。' },
        ),
      },
    ],
    reorder: [
      {
        caption: '多路径转发时，后发出的分组可能先到。',
        durationMs: 1800,
        flights: [
          { id: 'p1', label: '1', kind: 'data', from: 'sender', stagger: 0 },
          { id: 'p2', label: '2', kind: 'data', from: 'sender', stagger: 0.12 },
          { id: 'p3', label: '3', kind: 'data', from: 'sender', stagger: 0.24 },
        ],
        log: '源按 1、2、3 发出，目的端看到的顺序可能变成 2、3、1。',
        sceneAfter: scene(
          '乱序到达。可靠传输还要保证交付给上层的顺序与发送顺序一致。',
          '不可靠信道：多路径乱序',
          host('源', '发送端', '已发出', ['发送顺序 1 2 3']),
          host('目的', '接收端', '乱序到达', ['到达顺序 2 3 1']),
          { note: '课件指出：消息会发生乱序。' },
        ),
      },
    ],
  }

  return scriptedSim(initial, steps[kind])
}
