import { host, scene } from '@/engine/helpers'
import type { Scene, StepResult } from '@/engine/types'
import { scriptedSim } from './scripted'

function snap(caption: string, sender: string[], receiver: string[]): Scene {
  return scene(
    caption,
    'TCP 在不可靠 IP 上做可靠字节流',
    host('主机 A', 'TCP 发送端', '流水线发送', sender),
    host('主机 B', 'TCP 接收端', '累积确认', receiver),
    { note: caption },
  )
}

export function createTcpByteSim() {
  const initial = snap('课件例子：对字节编号，ACK 表示下一个期望字节。', ['准备发送字符 C'], ['期望字节 79'])
  const steps: StepResult[] = [
    {
      caption: 'A 发送 Seq=42, ACK=79, data=C。确认号 79 是对前一次数据的确认。',
      durationMs: 1300,
      flights: [{ id: 'c1', label: 'Seq 42 C', kind: 'data', from: 'sender' }],
      log: '主机 A → B：Seq=42, ACK=79, data=C。',
      sceneAfter: snap('B 收到字符 C。', ['已发送 C', '等待确认'], ['收到 C', '下一期望 43']),
    },
    {
      caption: 'B 把 C 回送给 A：Seq=79, ACK=43。确认放在数据报文段里，这就是捎带。',
      durationMs: 1300,
      flights: [{ id: 'c2', label: 'ACK 43', kind: 'ack', from: 'receiver' }],
      log: '主机 B → A：Seq=79, ACK=43, data=C。',
      sceneAfter: snap('A 收到自己发出的 C 已被确认。', ['C 已被确认'], ['已回送 C']),
    },
    {
      caption: 'A 再发送不含数据的确认，ACK=80。',
      durationMs: 1200,
      flights: [{ id: 'c3', label: 'ACK 80', kind: 'ack', from: 'sender' }],
      log: '主机 A → B：Seq=43, ACK=80。',
      sceneAfter: snap('双方都确认了对方的字符 C。', ['确认完成'], ['收到 ACK 80']),
    },
  ]
  return scriptedSim(initial, steps)
}

export function createTcpFastSim() {
  const initial = snap('快速重传例子：先成功发送 Seq=92 的 8 字节，再观察后续丢包。', ['SendBase=92'], ['期望 92'])
  const steps: StepResult[] = [
    {
      caption: 'A 发送 Seq=92、8 字节数据，B 回 ACK=100。',
      durationMs: 1300,
      flights: [{ id: 't0', label: 'Seq 92', kind: 'data', from: 'sender' }],
      log: 'Seq=92 到达，ACK=100。',
      sceneAfter: snap('第一段已确认。', ['SendBase=100'], ['期望 100']),
    },
    {
      caption: '随后 Seq=100 的报文段丢失，后面的报文段仍可能到达。',
      durationMs: 1400,
      flights: [
        { id: 't1', label: 'Seq 100', kind: 'data', from: 'sender', lost: true },
        { id: 't2', label: 'Seq 120', kind: 'data', from: 'sender', stagger: 0.18 },
      ],
      log: 'Seq=100 丢失，后续报文段到达并形成序号间隙。',
      sceneAfter: snap('接收方缓存失序段，确认号仍停在 100。', ['最早未确认 100'], ['缓存失序段', '期望 100']),
    },
    {
      caption: '因为仍在等待字节 100，接收方连续送出重复的 ACK=100。',
      durationMs: 1300,
      flights: [
        { id: 'd1', label: 'ACK 100', kind: 'ack', from: 'receiver' },
        { id: 'd2', label: 'ACK 100', kind: 'ack', from: 'receiver', stagger: 0.2 },
        { id: 'd3', label: 'ACK 100', kind: 'ack', from: 'receiver', stagger: 0.4 },
      ],
      log: '3 次重复 ACK=100。',
      sceneAfter: snap('发送方据此判断 Seq=100 很可能丢失。', ['重复 ACK 计数到 3'], ['继续重复 ACK 100']),
    },
    {
      caption: '收到 3 次重复确认后，立即重传 Seq=100，不必等到超时。',
      durationMs: 1300,
      flights: [{ id: 't3', label: 'Seq 100', kind: 'data', from: 'sender' }],
      log: '快速重传 Seq=100。',
      sceneAfter: snap('丢失报文段被补上。', ['已快速重传'], ['缺口被填上']),
    },
    {
      caption: '缺口填上后，累积确认向前推进。TCP 超时也只重传最早未确认的那一个报文段。',
      durationMs: 1100,
      flights: [{ id: 'd4', label: 'ACK 140', kind: 'ack', from: 'receiver' }],
      log: '累积确认推进发送窗口。',
      sceneAfter: snap('TCP 结合了 GBN 的累积确认与 SR 的缓存、少量重传。', ['SendBase 前移'], ['按序交付']),
    },
  ]
  return scriptedSim(initial, steps)
}
