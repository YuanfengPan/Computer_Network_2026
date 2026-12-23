import {
  SLIDE_CHECKSUM,
  SLIDE_SUM,
  SLIDE_WORDS,
  UDP_EXAMPLE,
  bin16,
  checksumSteps,
  foldAdd,
  hex16,
  internetChecksum,
  udpChecksumWords,
} from './checksum'

export type ChecksumScene = 'slide' | 'udp'
export type ChecksumFault = 'none' | 'bit-flip' | 'paired-flip' | 'skip'

export interface ChecksumView {
  stateId: string
  caption: string
  title: string
  rows: { label: string; bits: string; note: string }[]
  carryNote: string
  resultNote: string
  events: { id: string; text: string; at: number }[]
  durationMs: number
}

const DURATION = 10000

function phaseAt(timeMs: number): number {
  if (timeMs < 1200) return 0
  if (timeMs < 2600) return 1
  if (timeMs < 4200) return 2
  if (timeMs < 5800) return 3
  if (timeMs < 7400) return 4
  if (timeMs < 9000) return 5
  return 6
}

export function checksumView(timeMs: number, scene: ChecksumScene, fault: ChecksumFault): ChecksumView {
  const phase = phaseAt(timeMs)
  if (scene === 'slide') {
    return slideView(timeMs, phase, fault)
  }
  return udpView(timeMs, phase, fault)
}

function slideView(timeMs: number, phase: number, fault: ChecksumFault): ChecksumView {
  const words: number[] = [SLIDE_WORDS[0], SLIDE_WORDS[1]]
  if (fault === 'bit-flip') words[0] = words[0] ^ 0x0001
  if (fault === 'paired-flip') {
    words[0] = words[0] ^ 0x0001
    words[1] = words[1] ^ 0x0001
  }
  const computed = internetChecksum([SLIDE_WORDS[0], SLIDE_WORDS[1]])
  const added = foldAdd(words[0], words[1])
  const rows: ChecksumView['rows'] = []
  const events: ChecksumView['events'] = []

  const push = (at: number, text: string, id: string) => {
    if (timeMs >= at) events.push({ id, text, at })
  }
  push(0, '开始按课件例子计算两个 16 位整数的校验和', 'start')

  if (phase >= 0) {
    rows.push({ label: '第 1 个 16 位整数', bits: bin16(words[0]), note: hex16(words[0]) })
  }
  if (phase >= 1) {
    rows.push({ label: '第 2 个 16 位整数', bits: bin16(words[1]), note: hex16(words[1]) })
    push(1200, '取出第二个 16 位整数', 'w2')
  }
  if (phase >= 2) {
    rows.push({
      label: '相加，尚未回卷',
      bits: added.raw.toString(2).padStart(17, '0'),
      note: added.carry ? '最高位产生进位' : '没有进位',
    })
    push(2600, '两个整数相加', 'add')
  }
  if (phase >= 3) {
    rows.push({
      label: '进位回卷后的和',
      bits: bin16(added.folded),
      note: added.carry ? '把进位 1 加到低 16 位' : '无需回卷',
    })
    push(4200, added.carry ? '进位回卷：最高位的 1 加到低位' : '本次相加没有溢出', 'wrap')
  }
  if (phase >= 4) {
    rows.push({
      label: '发送方校验和（和的反码）',
      bits: bin16(computed.checksum),
      note: hex16(computed.checksum),
    })
    push(5800, `取反得到校验和 ${hex16(computed.checksum)}`, 'inv')
  }

  let stateId = 'l07-ck-start'
  let caption = '课件第 23 页例子：两个 16 位整数相加，进位回卷，再取反。'
  let carryNote = '尚未相加'
  let resultNote = '等待计算'
  let receiver = 0

  if (phase >= 1) {
    stateId = 'l07-ck-words'
    caption = '两个操作数已经列出。课件要求把报文看成 16 位整数序列。'
  }
  if (phase >= 2) {
    stateId = 'l07-ck-adding'
    caption = '正在相加。若最高位产生进位，下一步要把这个 1 加回低 16 位。'
    carryNote = added.carry ? '看见进位 1' : '无进位'
  }
  if (phase >= 3) {
    stateId = 'l07-ck-wrapped'
    caption = `回卷后的和是 ${hex16(added.folded)}。课件把这一步标为 wraparound。`
    carryNote = '回卷完成'
  }
  if (phase >= 4) {
    stateId = 'l07-ck-inverted'
    caption = `对回卷后的和取反，得到校验和 ${hex16(computed.checksum)}。这是课件例子的结果。`
    resultNote = `校验和 ${hex16(SLIDE_CHECKSUM)}`
  }
  if (phase >= 5) {
    const skip = fault === 'skip'
    const field = skip ? 0 : computed.checksum
    receiver = foldAdd(added.folded, field).folded
    stateId = skip
      ? 'l07-ck-skipped'
      : receiver === 0xffff
        ? fault === 'paired-flip'
          ? 'l07-ck-paired-miss'
          : 'l07-ck-receiver-ffff'
        : 'l07-ck-receiver-bad'
    if (skip) {
      caption = '校验和是可选的。本场景不计算，字段填 0，接收方不做检验。'
      resultNote = '字段为 0，未检验'
    } else if (receiver === 0xffff && fault === 'paired-flip') {
      caption =
        '两个整数在同一位上成对翻转。和没有变，接收方仍得到 0xFFFF，校验和漏检。课件把这类错误交给应用层发现。'
      resultNote = '结果 0xFFFF，但数据已经成对翻转'
    } else if (receiver === 0xffff) {
      caption = '接收方把数据和校验和一起相加，结果为 0xFFFF，认为没有错误。'
      resultNote = '接收方求和 = FFFF'
    } else {
      caption = '途中有一个比特翻转。接收方求和不是 0xFFFF，报文被丢弃。'
      resultNote = `接收方求和 = ${hex16(receiver)}，丢弃`
    }
    push(7400, resultNote, 'recv')
    rows.push({
      label: '接收方求和',
      bits: bin16(receiver),
      note: resultNote,
    })
  }
  if (phase >= 6) {
    caption = `${caption} 计算结束。`
  }

  if (phase === 4 && fault === 'none') {
    resultNote = `校验和 ${hex16(SLIDE_CHECKSUM)}，回卷和 ${hex16(SLIDE_SUM)}`
  }

  return {
    stateId,
    caption,
    title: '课件两个 16 位整数',
    rows,
    carryNote,
    resultNote,
    events,
    durationMs: DURATION,
  }
}

function udpView(timeMs: number, phase: number, fault: ChecksumFault): ChecksumView {
  const words = udpChecksumWords({
    srcIp: UDP_EXAMPLE.srcIp,
    dstIp: UDP_EXAMPLE.dstIp,
    srcPort: UDP_EXAMPLE.srcPort,
    dstPort: UDP_EXAMPLE.dstPort,
    data: UDP_EXAMPLE.data,
  })
  const computed = internetChecksum(words)
  const steps = checksumSteps(words)
  const shown = Math.min(steps.length, phase === 0 ? 1 : phase === 1 ? 4 : phase === 2 ? 8 : steps.length)
  const rows: ChecksumView['rows'] = steps.slice(0, shown).map((step) => ({
    label: `加入 ${hex16(step.word)}`,
    bits: bin16(step.folded),
    note: step.carry ? `进位回卷，当前和 ${hex16(step.folded)}` : `当前和 ${hex16(step.folded)}`,
  }))

  const events: ChecksumView['events'] = []
  if (timeMs >= 0) events.push({ id: 'u0', text: 'UDP 校验和开始：伪首部、UDP 首部和数据，checksum 先填 0', at: 0 })
  if (timeMs >= 2600) events.push({ id: 'u1', text: '逐个加入 16 位字，溢出则回卷', at: 2600 })
  if (timeMs >= 5800) events.push({ id: 'u2', text: `取反得到校验和 ${hex16(computed.checksum)}`, at: 5800 })

  let stateId = phase < 4 ? 'l07-udpck-adding' : 'l07-udpck-inverted'
  let caption = '计算 UDP 校验和时，要包括伪首部、UDP 首部和数据。计算时 checksum 字段填 0。'
  let resultNote = `已累加 ${shown} / ${steps.length} 个 16 位字`
  let carryNote = steps[shown - 1]?.carry ? '当前步发生回卷' : '当前步无回卷'

  if (phase >= 4) {
    caption = `全部字相加并回卷后取反，校验和为 ${hex16(computed.checksum)}。`
    resultNote = hex16(computed.checksum)
    stateId = 'l07-udpck-inverted'
  }

  if (phase >= 5) {
    const recvWords = udpChecksumWords({
      srcIp: UDP_EXAMPLE.srcIp,
      dstIp: fault === 'bit-flip' ? '192.168.1.21' : UDP_EXAMPLE.dstIp,
      srcPort: UDP_EXAMPLE.srcPort,
      dstPort: UDP_EXAMPLE.dstPort,
      data: UDP_EXAMPLE.data,
      checksumField: fault === 'skip' ? 0 : computed.checksum,
    })
    if (fault === 'paired-flip') {
      // 课件：两个 16 位整数在同一个 bit 位上成对翻转，和可以保持不变。
      recvWords[recvWords.length - 1] = recvWords[recvWords.length - 1] ^ 0x0001
      recvWords[6] = recvWords[6] ^ 0x0001
    }
    const sum = internetChecksum(recvWords).sum
    if (fault === 'skip') {
      stateId = 'l07-udpck-skipped'
      caption = '不计算校验和时字段填 0。接收方看到 0 后不做检验。'
      resultNote = '未检验'
    } else if (sum === 0xffff && fault === 'paired-flip') {
      stateId = 'l07-udpck-paired-miss'
      caption = '同一位成对翻转后，接收方求和仍是 0xFFFF，校验和没有发现错误。'
      resultNote = '漏检，和仍为 FFFF'
    } else if (sum === 0xffff && fault === 'none') {
      stateId = 'l07-udpck-receiver-ffff'
      caption = '接收方连同校验和与伪首部一起求和，结果为 0xFFFF，认为没有错误。'
      resultNote = '接收方求和 = FFFF'
    } else {
      stateId = 'l07-udpck-receiver-bad'
      caption =
        fault === 'bit-flip'
          ? '目的 IP 被改成 192.168.1.21。伪首部使接收方求和不再是 0xFFFF，从而发现误投递。'
          : '接收方求和不是 0xFFFF，丢弃该报文。'
      resultNote = `接收方求和 = ${hex16(sum)}`
    }
    rows.push({ label: '接收方求和', bits: bin16(sum), note: resultNote })
    events.push({ id: 'u3', text: resultNote, at: 7400 })
    carryNote = '接收检验'
  }

  return {
    stateId,
    caption,
    title: 'UDP 伪首部校验和',
    rows,
    carryNote,
    resultNote,
    events,
    durationMs: DURATION,
  }
}

export const CHECKSUM_DURATION_MS = DURATION
