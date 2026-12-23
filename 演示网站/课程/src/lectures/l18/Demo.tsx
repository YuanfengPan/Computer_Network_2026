import { useEffect, useMemo, useState } from 'react'
import { Segmented, Switch } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import { CROSS, clamp01, lerp, runLearning } from './model'

type Scene = 'learn' | 'vlan' | 'cross'

const SCENE_MS: Record<Scene, number> = {
  learn: 10000,
  vlan: 9000,
  cross: 9000,
}

function hostBox(x: number, y: number, title: string, detail: string, active = false) {
  return (
    <g>
      <rect x={x} y={y} width="118" height="58" rx="8" fill={active ? '#fff7e6' : '#fff'} stroke="#0f3d68" />
      <text x={x + 59} y={y + 24} textAnchor="middle" fontSize="15" fill="#10233d">
        {title}
      </text>
      <text x={x + 59} y={y + 44} textAnchor="middle" fontSize="12" fill="#0f3d68">
        {detail}
      </text>
    </g>
  )
}

function LearnCanvas({ timeMs, durationMs, broadcast }: { timeMs: number; durationMs: number; broadcast: boolean }) {
  const results = useMemo(() => runLearning(broadcast), [broadcast])
  const slot = durationMs / results.length
  const index = Math.min(results.length - 1, Math.floor(timeMs / slot))
  const local = (timeMs - index * slot) / slot
  const result = results[index]
  const frame = broadcast
    ? [
        { src: 'MAC-A', dst: '广播', from: 1 },
        { src: 'MAC-B', dst: 'MAC-A', from: 2 },
      ][index]
    : [
        { src: 'MAC-A', dst: 'MAC-B', from: 1 },
        { src: 'MAC-B', dst: 'MAC-A', from: 2 },
        { src: 'MAC-A', dst: 'MAC-B', from: 1 },
      ][index]

  const ports = [
    { id: 1, x: 40, y: 70, name: '主机 A', mac: 'MAC-A' },
    { id: 2, x: 560, y: 70, name: '主机 B', mac: 'MAC-B' },
    { id: 3, x: 300, y: 250, name: '主机 C', mac: 'MAC-C' },
  ]
  const switchX = 300
  const switchY = 120
  const source = ports[frame.from - 1]
  const inbound = local < 0.45
  const arrived = local >= 0.45
  const packetX = inbound ? lerp(source.x + 20, switchX, local / 0.45) : switchX
  const packetY = inbound ? lerp(source.y + 10, switchY, local / 0.45) : switchY
  const shownTable = arrived ? result.table : index === 0 ? [] : results[index - 1].table

  return (
    <svg className="lecture-svg" viewBox="0 0 720 360" role="img" aria-label="交换机自学习" data-demo="learn" data-time={Math.round(timeMs)} data-action={arrived ? result.action : 'moving'}>
      <rect width="720" height="360" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        交换机从空表开始，按源地址逆向学习
      </text>
      {ports.map((port) => (
        <g key={port.id}>
          {hostBox(port.x, port.y, port.name, `${port.mac} · 端口 ${port.id}`, frame.from === port.id)}
          <line x1={port.x + 59} y1={port.y + (port.id === 3 ? 0 : 58)} x2={switchX + 60} y2={port.id === 3 ? 176 : switchY + 28} stroke="#9bb8d4" />
        </g>
      ))}
      <rect x={switchX} y={switchY} width="120" height="56" rx="8" fill="#0f3d68" />
      <text x={switchX + 60} y={switchY + 24} textAnchor="middle" fontSize="15" fill="#fff">
        交换机
      </text>
      <text x={switchX + 60} y={switchY + 44} textAnchor="middle" fontSize="12" fill="#fff">
        第 {index + 1} 帧
      </text>
      {inbound ? (
        <g data-packet="learn-frame" data-x={packetX.toFixed(1)}>
          <rect x={packetX} y={packetY} width="108" height="24" rx="4" fill="#c45c26" />
          <text x={packetX + 54} y={packetY + 16} textAnchor="middle" fontSize="12" fill="#fff">
            {frame.src}→{frame.dst}
          </text>
        </g>
      ) : null}
      {arrived && result.action === 'flood'
        ? result.outPorts.map((port) => {
            const target = ports[port - 1]
            const t = clamp01((local - 0.45) / 0.45)
            const x = lerp(switchX + 20, target.x + 16, t)
            const endY = port === 3 ? target.y - 28 : target.y + 36
            const y = lerp(switchY + 40, endY, t)
            return (
              <g key={port} data-packet={`flood-${port}`}>
                <rect x={x} y={y} width="70" height="22" rx="4" fill="#135200" />
                <text x={x + 35} y={y + 15} textAnchor="middle" fontSize="12" fill="#fff">
                  泛洪→{port}
                </text>
              </g>
            )
          })
        : null}
      {arrived && result.action === 'forward'
        ? result.outPorts.map((port) => {
            const target = ports[port - 1]
            const t = clamp01((local - 0.45) / 0.45)
            const x = lerp(switchX + 20, target.x + 16, t)
            const y = lerp(switchY, target.y + 8, t)
            return (
              <g key={port} data-packet={`forward-${port}`}>
                <rect x={x} y={y} width="70" height="22" rx="4" fill="#0f3d68" />
                <text x={x + 35} y={y + 15} textAnchor="middle" fontSize="12" fill="#fff">
                  单播→{port}
                </text>
              </g>
            )
          })
        : null}
      <text x="16" y="330" fontSize="14" fill="#10233d">
        MAC 表：
        {shownTable.map((entry) => `${entry.mac}→端口${entry.port}`).join('，') || '空'}
        {arrived ? `　动作：${result.action === 'flood' ? '泛洪' : result.action === 'forward' ? '单播转发' : '过滤'}` : '　帧正在进入交换机'}
      </text>
    </svg>
  )
}

function VlanCanvas({ timeMs, durationMs, otherVlan }: { timeMs: number; durationMs: number; otherVlan: boolean }) {
  const t = timeMs / durationMs
  const tagged = t >= 0.38 && t < 0.72
  const stripped = t >= 0.72
  const x = t < 0.28 ? lerp(36, 250, t / 0.28) : t < 0.62 ? lerp(250, 430, (t - 0.28) / 0.34) : lerp(430, 560, (t - 0.62) / 0.3)
  const dest = otherVlan ? '主机 D · VLAN 20' : '主机 C · VLAN 10'

  return (
    <svg className="lecture-svg" viewBox="0 0 720 320" role="img" aria-label="802.1Q 标签" data-demo="vlan" data-time={Math.round(timeMs)} data-tagged={tagged ? 'yes' : 'no'}>
      <rect width="720" height="320" fill="#f7fbff" />
      <text x="16" y="28" fontSize="16" fill="#0f3d68">
        跨交换机：trunk 上插入 802.1Q 标签，离开时剥掉
      </text>
      {hostBox(16, 70, '主机 A', 'VLAN 10', t < 0.3)}
      {hostBox(300, 48, '交换机 1', 'trunk 端口', tagged)}
      {hostBox(470, 48, '交换机 2', 'trunk 端口', t >= 0.62)}
      {hostBox(586, 150, otherVlan ? '主机 D' : '主机 C', dest, stripped)}
      <line x1="134" y1="100" x2="300" y2="78" stroke="#9bb8d4" />
      <line x1="418" y1="76" x2="470" y2="76" stroke="#c45c26" strokeWidth="4" />
      <text x="444" y="68" textAnchor="middle" fontSize="12" fill="#c45c26">
        trunk
      </text>
      <line x1="530" y1="106" x2="640" y2="150" stroke="#9bb8d4" />
      <g data-packet="vlan-frame" data-x={x.toFixed(1)}>
        <rect x={x} y="118" width={tagged ? 128 : 96} height="28" rx="4" fill={tagged ? '#c45c26' : '#0f3d68'} />
        <text x={x + (tagged ? 64 : 48)} y="137" textAnchor="middle" fontSize="12" fill="#fff">
          {tagged ? '帧 + 0x8100' : stripped ? '已剥标签' : '无标签帧'}
        </text>
      </g>
      <text x="16" y="230" fontSize="14" fill="#10233d">
        {t < 0.28
          ? '主机 A 发出普通以太网帧，接入端口属于 VLAN 10。'
          : t < 0.38
            ? '交换机 1 确认该帧要走 trunk。'
            : t < 0.72
              ? 'trunk 上插入标签：类型 0x8100，VLAN ID=10，并重算 CRC。'
              : otherVlan
                ? '目的主机在 VLAN 20。标签剥掉后，VLAN 10 的帧不会交给主机 D。'
                : '交换机 2 剥掉标签，把帧从 VLAN 10 的接入端口交给主机 C。'}
      </text>
      <text x="16" y="262" fontSize="14" fill="#10233d">
        标签字段：3 位优先级，1 位类型，12 位 VLAN ID。不同 VLAN 之间要经过三层设备。
      </text>
      <text x="16" y="292" fontSize="14" fill="#0f3d68">
        当前标签状态：{tagged ? '已加上 802.1Q' : stripped ? '已剥掉' : '尚未加标签'}
      </text>
    </svg>
  )
}

function CrossCanvas({ timeMs, durationMs }: { timeMs: number; durationMs: number }) {
  const t = timeMs / durationMs
  const firstHop = t < 0.48
  const x = firstHop ? lerp(24, 280, t / 0.48) : lerp(360, 540, (t - 0.55) / 0.4)
  const macSrc = firstHop ? CROSS.aMac : CROSS.rRightMac
  const macDst = firstHop ? CROSS.rLeftMac : CROSS.bMac

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="跨子网地址变化" data-demo="cross" data-time={Math.round(timeMs)}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="26" fontSize="16" fill="#0f3d68">
        跨子网：IP 保持为 A 到 B，MAC 逐跳改写
      </text>
      {hostBox(16, 56, '主机 A', CROSS.aIp, firstHop)}
      <rect x="300" y="70" width="120" height="70" rx="8" fill="#fff" stroke="#0f3d68" />
      <text x="360" y="98" textAnchor="middle" fontSize="15">
        路由器 R
      </text>
      <text x="360" y="120" textAnchor="middle" fontSize="12">
        两个接口
      </text>
      {hostBox(586, 56, '主机 B', CROSS.bIp, !firstHop && t > 0.9)}
      <line x1="134" y1="86" x2="300" y2="100" stroke="#9bb8d4" />
      <line x1="420" y1="100" x2="586" y2="86" stroke="#9bb8d4" />
      {t < 0.95 ? (
        <g data-packet="cross-frame" data-x={x.toFixed(1)}>
          <rect x={x} y="160" width="168" height="46" rx="4" fill="#0f3d68" />
          <text x={x + 84} y="178" textAnchor="middle" fontSize="11" fill="#fff">
            {macSrc}
          </text>
          <text x={x + 84} y="194" textAnchor="middle" fontSize="11" fill="#fff">
            → {macDst}
          </text>
        </g>
      ) : null}
      <text x="16" y="230" fontSize="14" fill="#10233d">
        IP 源 {CROSS.aIp}　IP 目的 {CROSS.bIp}　这一对地址在两跳上都不变
      </text>
      <text x="16" y="258" fontSize="14" fill="#10233d">
        第一跳 MAC：{CROSS.aMac} → {CROSS.rLeftMac}
      </text>
      <text x="16" y="284" fontSize="14" fill="#10233d">
        第二跳 MAC：{CROSS.rRightMac} → {CROSS.bMac}
      </text>
      <text x="16" y="314" fontSize="14" fill="#0f3d68">
        {firstHop ? '当前在第一跳，目的 MAC 是网关接口。' : t < 0.55 ? '路由器去掉旧帧头，按目的 IP 重新封装。' : '当前在第二跳，目的 MAC 已换成主机 B。'}
      </text>
    </svg>
  )
}

function caption(scene: Scene, timeMs: number, durationMs: number, broadcast: boolean, otherVlan: boolean): string {
  const t = timeMs / durationMs
  if (scene === 'learn') {
    if (broadcast) return '广播帧的目的地址是 FF-FF-FF-FF-FF-FF。交换机学习源地址后，从除进入端口以外的端口泛洪。'
    if (t < 0.33) return t < 0.15 ? '第一帧正从 A 送往交换机。表还是空的。' : '交换机已记下 MAC-A 在端口 1。目的 MAC-B 未知，于是向其他端口泛洪。'
    if (t < 0.66) return t < 0.48 ? 'B 的回复正在送往交换机。' : '交换机学会 MAC-B 在端口 2，并且已经知道 A 在端口 1，于是单播转发。'
    return 'A 再次发往 B。目的端口与源端口不同，交换机只从端口 2 送出。'
  }
  if (scene === 'vlan') {
    return otherVlan
      ? '目的改到 VLAN 20 后，带 VLAN 10 标签的帧不会进入另一个广播域。'
      : '同一 VLAN 的帧在 trunk 上加上 802.1Q 标签，到达对端交换机后再剥掉。'
  }
  return t < 0.5
    ? '主机 A 把帧交给网关。IP 目的仍是 B，MAC 目的是路由器左侧接口。'
    : '路由器换上新的源 MAC 和目的 MAC，IP 地址继续保持到主机 B。'
}

function events(scene: Scene, timeMs: number, durationMs: number, broadcast: boolean) {
  const t = timeMs / durationMs
  const rows =
    scene === 'learn'
      ? [
          { id: '1', text: broadcast ? 'A 发出广播帧，交换机学习 MAC-A' : 'A 发往未知的 B，交换机泛洪', at: 0.2 },
          { id: '2', text: 'B 的回复让交换机学会 MAC-B，并单播给 A', at: 0.55 },
          { id: '3', text: broadcast ? '广播过程结束' : '已知目的后，后续帧改为单播', at: 0.85 },
        ]
      : scene === 'vlan'
        ? [
            { id: '1', text: '接入链路上的帧还没有 VLAN 标签', at: 0.1 },
            { id: '2', text: '进入 trunk 时插入 0x8100 和 VLAN ID', at: 0.42 },
            { id: '3', text: '离开 trunk 后剥掉标签并重算 CRC', at: 0.78 },
          ]
        : [
            { id: '1', text: '第一跳使用 A 和网关的 MAC', at: 0.15 },
            { id: '2', text: '路由器保持 IP 地址并改写链路层地址', at: 0.52 },
            { id: '3', text: '第二跳使用路由器和 B 的 MAC', at: 0.8 },
          ]
  return rows.filter((row) => t >= row.at).map(({ id, text }) => ({ id, text }))
}

export function lecture18State(scene: Scene, timeMs: number, durationMs: number, broadcast: boolean, otherVlan: boolean): string {
  const t = timeMs / durationMs
  if (scene === 'learn' && !broadcast && t >= 0.16 && t < 0.32) return 'l18-learn-flood'
  if (scene === 'learn' && !broadcast && t >= 0.98) return 'l18-learn-unicast'
  if (scene === 'vlan' && !otherVlan && t >= 0.45 && t < 0.7) return 'l18-vlan-tagged'
  if (scene === 'vlan' && !otherVlan && t >= 0.98) return 'l18-vlan-stripped'
  if (scene === 'cross' && t >= 0.2 && t < 0.45) return 'l18-cross-hop1'
  if (scene === 'cross' && t >= 0.98) return 'l18-cross-done'
  return `l18-${scene}-running`
}

export function Lecture18Demo({ onState }: { onState: (stateId: string) => void }) {
  const [scene, setScene] = useState<Scene>('learn')
  const [broadcast, setBroadcast] = useState(false)
  const [otherVlan, setOtherVlan] = useState(false)
  const durationMs = SCENE_MS[scene]
  const player = useTimelinePlayer(durationMs, 200)

  useEffect(() => {
    player.reset()
  }, [scene, broadcast, otherVlan, player.reset])

  const stateId = lecture18State(scene, player.timeMs, durationMs, broadcast, otherVlan)
  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const canvas =
    scene === 'learn' ? (
      <LearnCanvas timeMs={player.timeMs} durationMs={durationMs} broadcast={broadcast} />
    ) : scene === 'vlan' ? (
      <VlanCanvas timeMs={player.timeMs} durationMs={durationMs} otherVlan={otherVlan} />
    ) : (
      <CrossCanvas timeMs={player.timeMs} durationMs={durationMs} />
    )

  return (
    <PlayerShell
      title="交换、VLAN 标签与跨子网地址"
      caption={caption(scene, player.timeMs, durationMs, broadcast, otherVlan)}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={canvas}
      events={events(scene, player.timeMs, durationMs, broadcast)}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <div className="lecture-params">
          <Segmented
            value={scene}
            onChange={(value) => setScene(value as Scene)}
            options={[
              { label: '自学习与转发', value: 'learn' },
              { label: '802.1Q 标签', value: 'vlan' },
              { label: '跨子网逐跳', value: 'cross' },
            ]}
          />
          {scene === 'learn' ? (
            <label>
              <Switch checked={broadcast} onChange={setBroadcast} /> 改为发送广播帧
            </label>
          ) : null}
          {scene === 'vlan' ? (
            <label>
              <Switch checked={otherVlan} onChange={setOtherVlan} /> 目的改到另一个 VLAN
            </label>
          ) : null}
        </div>
      }
    />
  )
}
