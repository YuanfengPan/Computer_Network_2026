import { useEffect, useMemo, useState } from 'react'
import { InputNumber, Segmented, Switch } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import {
  CRC_D,
  CRC_FRAME,
  CRC_G,
  STUFF_FLAG,
  STUFF_PAYLOAD,
  backoffChoices,
  clamp01,
  crcDivide,
  crcRemainder,
  destuffBits,
  lerp,
  pureAlohaFrames,
  slottedAlohaFrames,
  stuffBits,
} from './model'

export type L17Scene = 'stuff' | 'crc' | 'aloha' | 'csma'

const SCENE_MS: Record<L17Scene, number> = {
  stuff: 9000,
  crc: 10000,
  aloha: 8000,
  csma: 9000,
}

function bitCells(
  bits: string,
  x: number,
  y: number,
  visible: number,
  highlight?: (index: number, bit: string) => string | undefined,
) {
  const shown = bits.slice(0, Math.max(0, visible))
  return shown.split('').map((bit, index) => {
    const fill = highlight?.(index, bit) ?? (bit === '1' ? '#0f3d68' : '#d9e6f2')
    const color = fill === '#d9e6f2' || fill === '#fff7e6' ? '#10233d' : '#fff'
    return (
      <g key={`${x}-${y}-${index}`}>
        <rect x={x + index * 22} y={y} width="20" height="24" rx="3" fill={fill} stroke="#8aa4bf" />
        <text x={x + index * 22 + 10} y={y + 17} textAnchor="middle" fontSize="13" fill={color}>
          {bit}
        </text>
      </g>
    )
  })
}

function StuffCanvas({ timeMs, durationMs }: { timeMs: number; durationMs: number }) {
  const stuffed = useMemo(() => stuffBits(STUFF_PAYLOAD), [])
  const destuffed = useMemo(() => destuffBits(stuffed.output), [stuffed.output])
  const sendCount = Math.min(stuffed.events.length, Math.floor((timeMs / (durationMs * 0.55)) * stuffed.events.length + 1e-6))
  const sent = stuffed.events.slice(0, sendCount)
  const sentBits = sent.map((event) => event.bit).join('')
  const recvStart = durationMs * 0.58
  const recvCount =
    timeMs < recvStart
      ? 0
      : Math.min(stuffed.output.length, Math.floor(((timeMs - recvStart) / (durationMs * 0.38)) * stuffed.output.length + 1e-6))
  const phase = timeMs < durationMs * 0.55 ? '发送方正在检查载荷并插入填充位' : timeMs < recvStart ? '信道上传送已填充的比特流' : '接收方按连续 5 个 1 的规则去掉填充位'
  const wireX = 40 + clamp01((timeMs - durationMs * 0.5) / (durationMs * 0.12)) * 520

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="比特填充与去填充" data-demo="stuff" data-time={Math.round(timeMs)}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        定界符 {STUFF_FLAG}　载荷 {STUFF_PAYLOAD}
      </text>
      <text x="16" y="52" fontSize="14" fill="#10233d">
        {phase}
      </text>
      <text x="16" y="82" fontSize="14" fill="#10233d">
        原始载荷
      </text>
      {bitCells(STUFF_PAYLOAD, 16, 92, STUFF_PAYLOAD.length)}
      <text x="16" y="146" fontSize="14" fill="#10233d">
        已发出 {sentBits.length} 位{sent.some((event) => event.stuffed) ? '，含填充 0' : ''}
      </text>
      {bitCells(sentBits, 16, 156, sentBits.length, (index) => (sent[index]?.stuffed ? '#c45c26' : undefined))}
      <rect x="16" y="198" width="688" height="36" rx="6" fill="#e8f1fa" stroke="#9bb8d4" />
      <text x="24" y="221" fontSize="13" fill="#0f3d68">
        信道
      </text>
      {timeMs >= durationMs * 0.5 && timeMs < recvStart ? (
        <g data-packet="stuffed-bits">
          <rect x={wireX} y="204" width="72" height="24" rx="4" fill="#0f3d68" />
          <text x={wireX + 36} y="221" textAnchor="middle" fontSize="12" fill="#fff">
            填充流
          </text>
        </g>
      ) : null}
      <text x="16" y="262" fontSize="14" fill="#10233d">
        接收已检查 {recvCount} 位，去掉 {destuffed.dropped.filter((index) => index < recvCount).length} 个填充 0
      </text>
      {bitCells(stuffed.output, 16, 274, recvCount, (index) => (destuffed.dropped.includes(index) ? '#a8071a' : undefined))}
      {recvCount >= stuffed.output.length ? (
        <text x="430" y="262" fontSize="14" fill="#0f3d68">
          还原 {destuffed.payload}
        </text>
      ) : null}
    </svg>
  )
}

function CrcCanvas({
  timeMs,
  durationMs,
  flipBit,
}: {
  timeMs: number
  durationMs: number
  flipBit: boolean
}) {
  const division = useMemo(() => crcDivide(CRC_D, CRC_G), [])
  const stepIndex = Math.min(division.steps.length, Math.floor((timeMs / (durationMs * 0.72)) * division.steps.length + 1e-6))
  const step = stepIndex === 0 ? null : division.steps[stepIndex - 1]
  const bits = step ? step.after : division.dividend
  const checkStart = durationMs * 0.76
  const frame = flipBit ? `${CRC_FRAME.slice(0, 4)}${CRC_FRAME[4] === '1' ? '0' : '1'}${CRC_FRAME.slice(5)}` : CRC_FRAME
  const checkRem = crcRemainder(frame, CRC_G)
  const checking = timeMs >= checkStart
  const fly = checking ? clamp01((timeMs - checkStart) / (durationMs * 0.16)) : 0

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="CRC 模 2 除法" data-demo="crc" data-time={Math.round(timeMs)} data-remainder={checking ? checkRem : division.remainder}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        D={CRC_D}　G={CRC_G}　在 D 后补 5 个 0
      </text>
      <text x="16" y="52" fontSize="14" fill="#10233d">
        {step
          ? `第 ${stepIndex} 步：窗口 ${step.window}${
              step.xored
                ? ` 与 G 模 2 加，得到 ${step.after.slice(step.index, step.index + CRC_G.length)}`
                : ' 最高位为 0，窗口右移'
            }`
          : '尚未开始除法，被除数停在 D·2^5'}
      </text>
      {bitCells(bits, 16, 72, bits.length, (index) => {
        if (!step) return undefined
        if (index >= step.index && index < step.index + CRC_G.length) return step.xored ? '#c45c26' : '#d48806'
        return undefined
      })}
      <text x="16" y="122" fontSize="14" fill="#10233d">
        生成多项式 G
      </text>
      {bitCells(CRC_G, 16, 132, CRC_G.length)}
      <text x="180" y="150" fontSize="14" fill="#10233d">
        当前余数走向 {stepIndex >= division.steps.length ? division.remainder : '计算中'}
      </text>
      <rect x="16" y="180" width="688" height="64" rx="8" fill="#e8f1fa" stroke="#9bb8d4" />
      <text x="28" y="206" fontSize="14" fill="#0f3d68">
        发送帧 {CRC_D} + R
      </text>
      {timeMs >= durationMs * 0.72 ? (
        <g data-packet="crc-frame">
          <rect x={lerp(28, 560, fly || (checking ? 0 : clamp01((timeMs - durationMs * 0.72) / (durationMs * 0.04))))} y="214" width="132" height="22" rx="4" fill="#0f3d68" />
          <text
            x={lerp(94, 626, fly || (checking ? 0 : clamp01((timeMs - durationMs * 0.72) / (durationMs * 0.04))))}
            y="230"
            textAnchor="middle"
            fontSize="12"
            fill="#fff"
          >
            {flipBit ? '出错帧' : CRC_FRAME}
          </text>
        </g>
      ) : null}
      <text x="16" y="276" fontSize="15" fill="#10233d">
        {checking
          ? `接收方用 G 再除 ${frame}，余数 ${checkRem}${checkRem === '00000' ? '，校验通过' : '，发现差错，丢弃该帧'}`
          : '发送方除完后把余数 R 附在数据后面'}
      </text>
      <text x="16" y="306" fontSize="14" fill="#10233d">
        课件结果：R=01110，实际传输 101000110101110
      </text>
    </svg>
  )
}

function AlohaCanvas({
  timeMs,
  durationMs,
  slotted,
  collide,
}: {
  timeMs: number
  durationMs: number
  slotted: boolean
  collide: boolean
}) {
  const frames = slotted ? slottedAlohaFrames(collide) : pureAlohaFrames(collide, 0.34)
  const t = timeMs / durationMs
  const overlapAt = frames.length > 1 ? Math.max(...frames.map((frame) => frame.start)) : Number.POSITIVE_INFINITY
  const overlapping = collide && frames.some((frame) => frame.collided) && t >= overlapAt
  return (
    <svg className="lecture-svg" viewBox="0 0 720 320" role="img" aria-label="ALOHA 冲突" data-demo="aloha" data-time={Math.round(timeMs)}>
      <rect width="720" height="320" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        {slotted ? '时隙 ALOHA：只在时隙起点发送' : '纯 ALOHA：有数据立即发送'}
      </text>
      {slotted
        ? [0, 1, 2].map((slot) => (
            <g key={slot}>
              <rect x={40 + slot * 220} y="48" width="200" height="28" fill={slot === 1 && collide ? '#fff1f0' : '#f0f5ff'} stroke="#9bb8d4" />
              <text x={140 + slot * 220} y="67" textAnchor="middle" fontSize="13" fill="#0f3d68">
                时隙 {slot + 1}
              </text>
            </g>
          ))
        : null}
      <text x="16" y="110" fontSize="14">
        站点 A
      </text>
      <text x="16" y="168" fontSize="14">
        站点 B
      </text>
      <rect x="90" y="188" width="600" height="78" rx="8" fill="#e8f1fa" stroke="#9bb8d4" />
      <text x="102" y="210" fontSize="13" fill="#0f3d68">
        共享信道
      </text>
      {frames.map((frame) => {
        const local = (t - frame.start) / (frame.end - frame.start)
        const visible = t >= frame.start && (frame.collided && overlapping ? t <= 0.92 : t <= frame.end + 0.08)
        if (!visible) return null
        const crashed = overlapping && frame.collided
        const x = crashed ? (frame.station === 'A' ? 300 : 356) : lerp(100, 560, Math.min(1, local))
        const y = frame.station === 'A' ? 96 : 154
        return (
          <g key={frame.id} data-packet={frame.id} data-x={x.toFixed(1)}>
            <rect x={x} y={crashed ? (frame.station === 'A' ? 198 : 228) : y} width="78" height="26" rx="4" fill={crashed ? '#a8071a' : frame.station === 'A' ? '#0f3d68' : '#135200'} />
            <text x={x + 39} y={(crashed ? (frame.station === 'A' ? 198 : 228) : y) + 18} textAnchor="middle" fontSize="13" fill="#fff">
              {crashed ? `${frame.id} 冲突` : `${frame.station} 帧`}
            </text>
          </g>
        )
      })}
      <text x="16" y="292" fontSize="14" fill="#10233d">
        {overlapping
          ? '两帧在信道上重叠，冲突帧被破坏，稍后重传。'
          : t < (frames[0]?.start ?? 0)
            ? '站点 A 的帧还没有进入信道。'
            : collide && t < overlapAt
              ? '站点 A 的帧正在信道上。站点 B 尚未发送，所以还没有冲突。'
              : collide
                ? '两帧的发送时间错开，这一次没有重叠。'
                : '站点 A 的帧已经进入信道，这一帧可以成功到达。'}
      </text>
    </svg>
  )
}

function CsmaCanvas({
  timeMs,
  durationMs,
  collide,
  collisionCount,
  choiceK,
}: {
  timeMs: number
  durationMs: number
  collide: boolean
  collisionCount: number
  choiceK: number
}) {
  const t = timeMs / durationMs
  const listenEnd = 0.12
  const aSend = 0.16
  const bSend = 0.28
  const detect = 0.46
  const jamEnd = 0.56
  const backoffEnd = 0.82
  const choices = backoffChoices(collisionCount)
  const k = choices.includes(choiceK) ? choiceK : choices[0]
  const backoffLeft = t < jamEnd ? k : t >= backoffEnd ? 0 : Math.ceil(k * (1 - (t - jamEnd) / (backoffEnd - jamEnd)))
  const aX = t < aSend ? 168 : collide ? (t < detect ? lerp(168, 292, (t - aSend) / (detect - aSend)) : 168) : lerp(168, 470, (t - aSend) / (0.78 - aSend))
  const bX = !collide ? 482 : t < bSend ? 482 : t < detect ? lerp(482, 348, (t - bSend) / (detect - bSend)) : 482
  const showJam = collide && t >= detect && t < jamEnd
  const backingOff = collide && t >= jamEnd && t < backoffEnd
  const success = !collide && t >= 0.78

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="CSMA/CD 冲突与退避" data-demo="csma" data-time={Math.round(timeMs)} data-backoff={backoffLeft}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        CSMA/CD：先听后发，边发边听
      </text>
      <rect x="16" y="48" width="120" height="64" rx="8" fill="#fff" stroke="#0f3d68" />
      <text x="76" y="76" textAnchor="middle" fontSize="15">
        站点 A
      </text>
      <text x="76" y="98" textAnchor="middle" fontSize="13">
        {t < listenEnd ? '侦听中' : collide ? (t < detect ? '正在发送' : '已中止') : t < 0.78 ? '正在发送' : '发送完成'}
      </text>
      <rect x="584" y="48" width="120" height="64" rx="8" fill="#fff" stroke="#135200" />
      <text x="644" y="76" textAnchor="middle" fontSize="15">
        站点 B
      </text>
      <text x="644" y="98" textAnchor="middle" fontSize="13">
        {!collide ? '保持沉默' : t < bSend ? '侦听中' : t < detect ? '正在发送' : '已中止'}
      </text>
      <rect x="150" y="124" width="420" height="96" rx="8" fill="#e8f1fa" stroke="#9bb8d4" />
      <text x="162" y="144" fontSize="13" fill="#0f3d68">
        总线
      </text>
      {t >= aSend && (collide ? t < detect : t < 0.78) ? (
        <g data-packet="A-frame" data-x={aX.toFixed(1)}>
          <rect x={aX} y="156" width="70" height="26" rx="4" fill="#0f3d68" />
          <text x={aX + 35} y="174" textAnchor="middle" fontSize="13" fill="#fff">
            A 帧
          </text>
        </g>
      ) : null}
      {collide && t >= bSend && t < detect ? (
        <g data-packet="B-frame" data-x={bX.toFixed(1)}>
          <rect x={bX} y="182" width="70" height="26" rx="4" fill="#135200" />
          <text x={bX + 35} y="200" textAnchor="middle" fontSize="13" fill="#fff">
            B 帧
          </text>
        </g>
      ) : null}
      {showJam ? (
        <>
          <g data-packet="A-stopped">
            <rect x="168" y="156" width="86" height="26" rx="4" fill="#a8071a" />
            <text x="211" y="174" textAnchor="middle" fontSize="13" fill="#fff">
              A 已停发
            </text>
          </g>
          <g data-packet="B-stopped">
            <rect x="466" y="182" width="86" height="26" rx="4" fill="#a8071a" />
            <text x="509" y="200" textAnchor="middle" fontSize="13" fill="#fff">
              B 已停发
            </text>
          </g>
        </>
      ) : null}
      {showJam ? (
        <g data-packet="jam">
          <rect x="292" y="168" width="120" height="28" rx="4" fill="#a8071a" />
          <text x="352" y="187" textAnchor="middle" fontSize="14" fill="#fff">
            Jam 强化
          </text>
        </g>
      ) : null}
      {backingOff ? (
        <g data-packet="backoff-clock">
          <rect x="168" y="156" width="220" height="44" rx="6" fill="#fff7e6" stroke="#d48806" />
          <text x="278" y="174" textAnchor="middle" fontSize="13" fill="#10233d">
            退避剩余 {backoffLeft}
          </text>
          <text x="278" y="192" textAnchor="middle" fontSize="12" fill="#0f3d68">
            K={k}，等待 512×K 比特
          </text>
        </g>
      ) : null}
      <text x="16" y="246" fontSize="15" fill="#10233d">
        {t < listenEnd
          ? '双方先侦听。信道空闲后，1-持续站点立即发送。'
          : collide && t < detect
            ? '传播时延使 B 在 A 的信号到达前也开始发送，冲突正在形成。'
            : collide && t < jamEnd
              ? '检测到冲突，立即停发并发送 Jam。'
              : collide && t < backoffEnd
                ? `第 ${collisionCount} 次冲突后，从 {0…${2 ** collisionCount - 1}} 选取 K=${k}，退避剩余 ${backoffLeft}。`
                : collide
                  ? '退避结束，站点重新侦听并准备重传。'
                  : success
                    ? '没有第二台站点发送，A 的帧完整走完总线。'
                    : 'A 正在发送，并继续侦听信道。'}
      </text>
      <text x="16" y="278" fontSize="14" fill="#10233d">
        退避计时 {collide && t >= jamEnd ? `${backoffLeft}` : '未启动'}　冲突窗口按最远两站传播时间的两倍计算
      </text>
      <rect x="16" y="294" width="400" height="18" rx="4" fill="#f0f0f0" />
      <rect
        x="16"
        y="294"
        width={400 * (collide && t >= jamEnd ? 1 - backoffLeft / Math.max(1, k) : 0)}
        height="18"
        rx="4"
        fill="#d48806"
      />
      <text x="428" y="308" fontSize="14" fill="#10233d">
        等待 512×K 比特时间
      </text>
    </svg>
  )
}

function captionFor(scene: L17Scene, timeMs: number, durationMs: number, collide: boolean, flipBit: boolean, slotted: boolean): string {
  const t = timeMs / durationMs
  if (scene === 'stuff') {
    if (t < 0.2) return '发送方从左到右检查载荷。连续出现 5 个 1 时，插入一个 0，避免载荷里出现定界符 01111110。'
    if (t < 0.58) return '填充后的比特正在进入信道。橙色格子是刚插入的填充位。'
    if (t < 0.95) return '接收方看到连续 5 个 1 后，若下一位是 0 就删掉这个填充位；若下一位是 1，则把它当作定界符。'
    return '去填充完成，载荷恢复为发送前的比特串。'
  }
  if (scene === 'crc') {
    if (t < 0.72) return '模 2 除法逐步推进。窗口最高位为 1 时与生成多项式按位异或，最高位为 0 时只右移。'
    if (flipBit) return '传输中有一位被翻转。接收方再除一次，余数不是 0，于是丢弃该帧。'
    return '发送串是 101000110101110。接收方再除以 G，余数为 0 则通过校验。'
  }
  if (scene === 'aloha') {
    const aStart = slotted ? 0.08 : 0.15
    if (t < aStart) return '站点 A 的帧还没有进入信道。'
    if (!collide) return '站点 A 的帧已经进入信道，这一帧可以成功到达。'
    const overlapAt = slotted ? 0.08 : 0.34
    if (t < overlapAt) return '站点 A 的帧已经进入信道。站点 B 的帧还没有进入信道，冲突要等两帧同时出现才会发生。'
    return slotted
      ? '两帧在同一个时隙起点重叠，冲突帧被破坏。'
      : '站点 B 的帧进入信道后与 A 重叠，冲突帧被破坏。'
  }
  if (!collide) return '站点 A 侦听到空闲后发送，并在发送过程中继续侦听。'
  if (t < 0.46) return '传播时延让站点 B 没能及时听到 A，双方都把帧送上总线。'
  if (t < 0.56) return '冲突被检测到后立即停发，并送出 Jam 信号。'
  if (t < 0.82) return '二进制指数退避的剩余次数随时间减少。暂停时这个计数停在当前值。'
  return '退避结束，站点回到先听后发。'
}

function eventsFor(scene: L17Scene, timeMs: number, durationMs: number, collide: boolean, slotted: boolean) {
  const t = timeMs / durationMs
  const items: { id: string; text: string; at: number }[] = []
  if (scene === 'stuff') {
    items.push({ id: 's1', text: '开始扫描原始载荷', at: 0.02 })
    items.push({ id: 's2', text: '连续 5 个 1 后插入填充 0', at: 0.28 })
    items.push({ id: 's3', text: '填充比特流进入信道', at: 0.52 })
    items.push({ id: 's4', text: '接收方删除填充位并还原载荷', at: 0.8 })
  } else if (scene === 'crc') {
    items.push({ id: 'c1', text: '在数据后补 5 个 0', at: 0.02 })
    items.push({ id: 'c2', text: '模 2 除法得到余数 01110', at: 0.7 })
    items.push({ id: 'c3', text: '接收方再次模 2 除并检查余数', at: 0.82 })
  } else if (scene === 'aloha') {
    items.push({ id: 'a1', text: '站点 A 把帧送上信道', at: slotted ? 0.08 : 0.15 })
    if (collide) items.push({ id: 'a2', text: '站点 B 的帧与 A 重叠，发生冲突', at: slotted ? 0.08 : 0.34 })
    else items.push({ id: 'a3', text: '站点 A 的帧成功走完信道', at: 0.6 })
  } else {
    items.push({ id: 'd1', text: '站点先侦听信道', at: 0.04 })
    items.push({ id: 'd2', text: '信道空闲，开始发送', at: 0.18 })
    if (collide) {
      items.push({ id: 'd3', text: '检测到冲突，停发并发送 Jam', at: 0.48 })
      items.push({ id: 'd4', text: '按二进制指数退避等待', at: 0.6 })
    } else {
      items.push({ id: 'd5', text: '帧发送完成，未检测到冲突', at: 0.75 })
    }
  }
  return items.filter((item) => t + 1e-6 >= item.at).map(({ id, text }) => ({ id, text }))
}

export function stateIdFor(scene: L17Scene, timeMs: number, durationMs: number, collide: boolean, flipBit: boolean): string {
  const t = durationMs <= 0 ? 0 : timeMs / durationMs
  if (scene === 'stuff' && t >= 0.98) return 'l17-stuff-done'
  if (scene === 'crc' && t >= 0.98) return flipBit ? 'l17-crc-error' : 'l17-crc-ok'
  if (scene === 'aloha' && collide && t >= 0.7) return 'l17-aloha-collision'
  if (scene === 'csma' && collide && t >= 0.6 && t < 0.82) return 'l17-csma-backoff'
  if (scene === 'csma' && collide && t >= 0.5) return 'l17-csma-jam'
  return `l17-${scene}-running`
}

export function Lecture17Demo({ onState }: { onState: (stateId: string) => void }) {
  const [scene, setScene] = useState<L17Scene>('stuff')
  const [collide, setCollide] = useState(true)
  const [slotted, setSlotted] = useState(false)
  const [flipBit, setFlipBit] = useState(false)
  const [collisionCount, setCollisionCount] = useState(2)
  const [choiceK, setChoiceK] = useState(2)
  const durationMs = SCENE_MS[scene]
  const player = useTimelinePlayer(durationMs, 200)

  useEffect(() => {
    player.reset()
  }, [scene, collide, slotted, flipBit, collisionCount, choiceK, player.reset])

  const stateId = stateIdFor(scene, player.timeMs, durationMs, collide, flipBit)
  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const canvas =
    scene === 'stuff' ? (
      <StuffCanvas timeMs={player.timeMs} durationMs={durationMs} />
    ) : scene === 'crc' ? (
      <CrcCanvas timeMs={player.timeMs} durationMs={durationMs} flipBit={flipBit} />
    ) : scene === 'aloha' ? (
      <AlohaCanvas timeMs={player.timeMs} durationMs={durationMs} slotted={slotted} collide={collide} />
    ) : (
      <CsmaCanvas
        timeMs={player.timeMs}
        durationMs={durationMs}
        collide={collide}
        collisionCount={collisionCount}
        choiceK={choiceK}
      />
    )

  return (
    <PlayerShell
      title="成帧、CRC 与冲突过程"
      caption={captionFor(scene, player.timeMs, durationMs, collide, flipBit, slotted)}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={canvas}
      events={eventsFor(scene, player.timeMs, durationMs, collide, slotted)}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <div className="lecture-params">
          <Segmented
            value={scene}
            onChange={(value) => setScene(value as L17Scene)}
            options={[
              { label: '比特填充', value: 'stuff' },
              { label: 'CRC 模 2 除', value: 'crc' },
              { label: 'ALOHA 冲突', value: 'aloha' },
              { label: 'CSMA/CD', value: 'csma' },
            ]}
          />
          {scene === 'aloha' || scene === 'csma' ? (
            <label>
              <Switch checked={collide} onChange={setCollide} /> 让第二台站点也发送
            </label>
          ) : null}
          {scene === 'aloha' ? (
            <label>
              <Switch checked={slotted} onChange={setSlotted} /> 改用时隙 ALOHA
            </label>
          ) : null}
          {scene === 'crc' ? (
            <label>
              <Switch checked={flipBit} onChange={setFlipBit} /> 翻转传输中的一位
            </label>
          ) : null}
          {scene === 'csma' ? (
            <>
              <label>
                第几次冲突{' '}
                <InputNumber min={1} max={4} value={collisionCount} onChange={(value) => setCollisionCount(value ?? 1)} />
              </label>
              <label>
                本次选取的 K{' '}
                <InputNumber
                  min={0}
                  max={2 ** collisionCount - 1}
                  value={Math.min(choiceK, 2 ** collisionCount - 1)}
                  onChange={(value) => setChoiceK(value ?? 0)}
                />
              </label>
            </>
          ) : null}
        </div>
      }
    />
  )
}
