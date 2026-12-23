import { useEffect, useState } from 'react'
import { Segmented, Switch } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import { MOBILE, associationSteps, lerp, type AssocMode } from './model'

type Scene = 'hidden' | 'assoc' | 'mobile'

const SCENE_MS: Record<Scene, number> = {
  hidden: 9000,
  assoc: 9000,
  mobile: 10000,
}

function node(x: number, y: number, title: string, detail: string, tone = '#0f3d68') {
  return (
    <g>
      <rect x={x} y={y} width="120" height="56" rx="8" fill="#fff" stroke={tone} />
      <text x={x + 60} y={y + 24} textAnchor="middle" fontSize="15" fill="#10233d">
        {title}
      </text>
      <text x={x + 60} y={y + 44} textAnchor="middle" fontSize="12" fill={tone}>
        {detail}
      </text>
    </g>
  )
}

function HiddenCanvas({ timeMs, durationMs, rts }: { timeMs: number; durationMs: number; rts: boolean }) {
  const t = timeMs / durationMs
  const collide = !rts && t > 0.42
  const aX = lerp(24, 292, Math.min(1, t / 0.4))
  const cX = lerp(576, 348, Math.min(1, t / 0.4))
  const rtsX = lerp(40, 300, (t - 0.12) / 0.14)
  const ctsToA = lerp(300, 40, (t - 0.28) / 0.14)
  const ctsToC = lerp(360, 560, (t - 0.28) / 0.14)
  const dataX = lerp(40, 300, (t - 0.44) / 0.22)
  const ackX = lerp(300, 40, (t - 0.7) / 0.14)
  const deferring = rts && t >= 0.36 && t < 0.88

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="隐藏终端与 RTS/CTS" data-demo="hidden" data-time={Math.round(timeMs)}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="26" fontSize="16" fill="#0f3d68">
        {rts ? 'RTS/CTS：先预约，再发送数据' : '隐藏终端：A 与 C 互相听不到'}
      </text>
      {node(16, 48, '站点 A', '能听到 B')}
      {node(300, 48, '站点 B', '接收方', '#135200')}
      {node(584, 48, '站点 C', deferring ? '推迟发送' : '能听到 B')}
      <text x="250" y="128" fontSize="13" fill="#a8071a">
        A 与 C 之间有遮挡
      </text>
      {!rts && t > 0.08 && t < 0.92 ? (
        <>
          <g data-packet="A-data" data-x={aX.toFixed(1)}>
            <rect x={aX} y="148" width="78" height="24" rx="4" fill={collide ? '#a8071a' : '#0f3d68'} />
            <text x={aX + 39} y="165" textAnchor="middle" fontSize="12" fill="#fff">
              {collide ? 'A 冲突' : 'A 数据'}
            </text>
          </g>
          <g data-packet="C-data" data-x={cX.toFixed(1)}>
            <rect x={cX} y="180" width="78" height="24" rx="4" fill={collide ? '#a8071a' : '#135200'} />
            <text x={cX + 39} y="197" textAnchor="middle" fontSize="12" fill="#fff">
              {collide ? 'C 冲突' : 'C 数据'}
            </text>
          </g>
        </>
      ) : null}
      {rts && t >= 0.12 && t < 0.28 ? (
        <g data-packet="rts" data-x={rtsX.toFixed(1)}>
          <rect x={rtsX} y="150" width="72" height="24" rx="4" fill="#0f3d68" />
          <text x={rtsX + 36} y="167" textAnchor="middle" fontSize="12" fill="#fff">
            RTS
          </text>
        </g>
      ) : null}
      {rts && t >= 0.28 && t < 0.44 ? (
        <>
          <g data-packet="cts" data-x={ctsToA.toFixed(1)}>
            <rect x={ctsToA} y="150" width="88" height="24" rx="4" fill="#d48806" />
            <text x={ctsToA + 44} y="167" textAnchor="middle" fontSize="12" fill="#fff">
              CTS
            </text>
          </g>
          <g data-packet="cts-c" data-x={ctsToC.toFixed(1)}>
            <rect x={ctsToC} y="182" width="88" height="24" rx="4" fill="#d48806" />
            <text x={ctsToC + 44} y="199" textAnchor="middle" fontSize="12" fill="#fff">
              CTS
            </text>
          </g>
        </>
      ) : null}
      {rts && t >= 0.44 && t < 0.68 ? (
        <g data-packet="reserved-data" data-x={dataX.toFixed(1)}>
          <rect x={dataX} y="168" width="78" height="24" rx="4" fill="#0f3d68" />
          <text x={dataX + 39} y="185" textAnchor="middle" fontSize="12" fill="#fff">
            A 数据
          </text>
        </g>
      ) : null}
      {rts && t >= 0.7 && t < 0.88 ? (
        <g data-packet="ack" data-x={ackX.toFixed(1)}>
          <rect x={ackX} y="168" width="72" height="24" rx="4" fill="#135200" />
          <text x={ackX + 36} y="185" textAnchor="middle" fontSize="12" fill="#fff">
            ACK
          </text>
        </g>
      ) : null}
      <text x="16" y="236" fontSize="15" fill="#10233d">
        {rts
          ? t < 0.12
            ? 'A 等待 DIFS 后发送 RTS。'
            : t < 0.28
              ? 'RTS 正在发往 B。这一小帧仍可能冲突。'
              : t < 0.44
                ? 'B 等待 SIFS 后广播 CTS。C 听到 CTS，推迟发送。'
                : t < 0.68
                  ? 'A 发送数据。C 仍在推迟，信道上只有这一帧。'
                  : t < 0.88
                    ? 'B 正确接收后等待 SIFS，再回 ACK。'
                    : '预约结束，其他站点可以重新竞争。'
          : collide
            ? '两帧在 B 处重叠。A 和 C 听不到对方，冲突发生在接收方。'
            : 'A 和 C 都准备向 B 发送。'}
      </text>
      <text x="16" y="300" fontSize="14" fill="#10233d">
        无线信号会衰减，发送时很难边发边听，所以 802.11 使用 CSMA/CA，并用 ACK 确认。
      </text>
    </svg>
  )
}

function AssocCanvas({ timeMs, durationMs, mode }: { timeMs: number; durationMs: number; mode: AssocMode }) {
  const steps = associationSteps(mode)
  const t = timeMs / durationMs
  const index = Math.min(steps.length - 1, Math.floor(t * steps.length))
  const local = t * steps.length - index
  const fromAp = mode === 'passive' ? index !== 1 : index === 1 || index === 3
  const x = fromAp ? lerp(470, 150, local) : lerp(150, 470, local)

  return (
    <svg className="lecture-svg" viewBox="0 0 720 300" role="img" aria-label="802.11 关联扫描" data-demo="assoc" data-time={Math.round(timeMs)} data-step={steps[index]}>
      <rect width="720" height="300" fill="#f7fbff" />
      <text x="16" y="26" fontSize="16" fill="#0f3d68">
        {mode === 'passive' ? '被动扫描：先听信标，再请求关联' : '主动扫描：先探测，再请求关联'}
      </text>
      {node(16, 70, '主机 H1', '尚未关联')}
      {node(560, 70, '接入点 AP', 'SSID 与 MAC')}
      <line x1="136" y1="98" x2="560" y2="98" stroke="#9bb8d4" />
      <g data-packet="assoc-msg" data-x={x.toFixed(1)}>
        <rect x={x} y="140" width="132" height="28" rx="4" fill="#0f3d68" />
        <text x={x + 66} y="159" textAnchor="middle" fontSize="12" fill="#fff">
          {steps[index]}
        </text>
      </g>
      <text x="16" y="210" fontSize="15" fill="#10233d">
        当前第 {index + 1} 步，共 {steps.length} 步：{steps[index]}
      </text>
      <text x="16" y="240" fontSize="14" fill="#10233d">
        主机关联之前不能发送网络层数据。信标帧携带 AP 的 SSID 和 MAC 地址。
      </text>
      <text x="16" y="270" fontSize="14" fill="#0f3d68">
        {t > 0.96 ? '关联响应已返回，H1 可以继续用 DHCP 获取地址。' : '报文正在主机和 AP 之间移动。'}
      </text>
    </svg>
  )
}

function MobileCanvas({ timeMs, durationMs, away }: { timeMs: number; durationMs: number; away: boolean }) {
  const t = timeMs / durationMs
  const hop = !away ? Math.min(1, t / 0.7) : t < 0.33 ? t / 0.33 : t < 0.66 ? (t - 0.33) / 0.33 : (t - 0.66) / 0.34
  const positions = away
    ? [
        [40, 250],
        [250, 250],
        [430, 250],
      ]
    : [[40, 250]]
  const segment = !away ? 0 : t < 0.33 ? 0 : t < 0.66 ? 1 : 2
  const from = positions[Math.min(segment, positions.length - 1)]
  const toX = !away ? 520 : segment === 0 ? 220 : segment === 1 ? 400 : 560
  const x = Math.min(524, lerp(from[0], toX, hop))
  const encapsulated = away && t >= 0.33 && t < 0.66
  const dest = encapsulated ? MOBILE.coa : MOBILE.permanent

  return (
    <svg className="lecture-svg" viewBox="0 0 720 340" role="img" aria-label="间接路由" data-demo="mobile" data-time={Math.round(timeMs)} data-dest={dest}>
      <rect width="720" height="340" fill="#f7fbff" />
      <text x="16" y="26" fontSize="16" fill="#0f3d68">
        {away ? '主机已离开归属网络，间接路由经过归属代理' : '主机仍在归属网络，报文直接送达永久地址'}
      </text>
      {node(16, 56, '通信者', '发往永久地址')}
      {node(220, 56, '归属代理', MOBILE.homeAgent)}
      {node(400, 56, '外部代理', away ? '被访网络' : '未使用', away ? '#135200' : '#8c8c8c')}
      {node(560, 150, '移动主机', away ? `COA ${MOBILE.coa}` : MOBILE.permanent)}
      <text x="16" y="150" fontSize="14" fill="#10233d">
        永久地址 {MOBILE.permanent}
      </text>
      {t < 0.96 ? (
        <g data-packet="mobile-datagram" data-x={x.toFixed(1)}>
          <rect x={x} y="230" width="176" height="36" rx="4" fill="#0f3d68" />
          <text x={x + 88} y="246" textAnchor="middle" fontSize="12" fill="#fff">
            目的 {dest}
          </text>
          <text x={x + 88} y="260" textAnchor="middle" fontSize="11" fill="#fff">
            {encapsulated ? '已封装' : '原始数据报'}
          </text>
        </g>
      ) : null}
      <text x="16" y="300" fontSize="14" fill="#10233d">
        {away
          ? t < 0.33
            ? '通信者仍把目的写成永久地址。'
            : t < 0.66
              ? '归属代理截获报文，封装后发往转交地址。'
              : '外部代理拆封，把报文交给移动主机。解封装后目的地址回到永久地址。'
          : '主机没有离开，归属代理不必转发。'}
      </text>
      <text x="16" y="324" fontSize="14" fill="#0f3d68">
        回复时，移动主机可以用永久地址作为源地址，直接回到通信者。
      </text>
    </svg>
  )
}

function caption(scene: Scene, timeMs: number, durationMs: number, rts: boolean, mode: AssocMode, away: boolean): string {
  const t = timeMs / durationMs
  if (scene === 'hidden') {
    if (!rts) return t < 0.42 ? 'A 和 C 都能到达 B，但彼此听不到，可能同时发送。' : '冲突出现在 B。画面上两帧都还在，并标成冲突。'
    return '打开 RTS/CTS 后，CTS 让其他站点推迟。数据帧发送期间不再和隐藏终端撞在一起。'
  }
  if (scene === 'assoc') {
    return mode === 'passive'
      ? '被动扫描依次是：AP 发信标，主机发关联请求，AP 回关联响应。'
      : '主动扫描依次是：主机广播探测请求，AP 回探测响应，然后才是关联请求和关联响应。'
  }
  if (!away) return '关闭“主机已离开”时，同一份报文直接到达仍在归属网络中的主机。'
  if (t < 0.33) return '通信者把报文发往永久地址 128.119.40.186。'
  if (t < 0.66) return '归属代理截获报文，封装后把目的改成转交地址 79.129.13.2。'
  return '外部代理拆封后，目的地址回到永久地址 128.119.40.186，再交给移动主机。'
}

function events(scene: Scene, timeMs: number, durationMs: number, rts: boolean, mode: AssocMode, away: boolean) {
  const t = timeMs / durationMs
  const rows =
    scene === 'hidden'
      ? rts
        ? [
            { id: '1', text: 'A 发送 RTS', at: 0.12 },
            { id: '2', text: 'B 广播 CTS，C 推迟发送', at: 0.3 },
            { id: '3', text: 'A 发送数据，B 返回 ACK', at: 0.7 },
          ]
        : [
            { id: '1', text: 'A 与 C 同时向 B 发送', at: 0.15 },
            { id: '2', text: '两帧在 B 处冲突', at: 0.45 },
          ]
      : scene === 'assoc'
        ? associationSteps(mode).map((text, index) => ({ id: String(index), text, at: (index + 0.2) / associationSteps(mode).length }))
        : away
          ? [
              { id: '1', text: '通信者发往永久地址', at: 0.1 },
              { id: '2', text: '归属代理封装并转发到转交地址', at: 0.4 },
              { id: '3', text: '外部代理把报文交给移动主机', at: 0.75 },
            ]
          : [{ id: '1', text: '报文直接送达归属网络中的主机', at: 0.4 }]
  return rows.filter((row) => t >= row.at).map(({ id, text }) => ({ id, text }))
}

export function lecture19State(scene: Scene, timeMs: number, durationMs: number, rts: boolean, mode: AssocMode, away: boolean): string {
  const t = timeMs / durationMs
  if (scene === 'hidden' && !rts && t >= 0.5 && t < 0.75) return 'l19-hidden-collision'
  if (scene === 'hidden' && rts && t >= 0.28 && t < 0.4) return 'l19-rts-cts'
  if (scene === 'assoc' && mode === 'passive' && t >= 0.98) return 'l19-assoc-passive'
  if (scene === 'assoc' && mode === 'active' && t >= 0.98) return 'l19-assoc-active'
  if (scene === 'mobile' && away && t >= 0.45 && t < 0.66) return 'l19-mobile-tunnel'
  if (scene === 'mobile' && away && t >= 0.98) return 'l19-mobile-delivered'
  return `l19-${scene}-running`
}

export function Lecture19Demo({ onState }: { onState: (stateId: string) => void }) {
  const [scene, setScene] = useState<Scene>('hidden')
  const [rts, setRts] = useState(false)
  const [mode, setMode] = useState<AssocMode>('passive')
  const [away, setAway] = useState(true)
  const durationMs = SCENE_MS[scene]
  const player = useTimelinePlayer(durationMs, 200)

  useEffect(() => {
    player.reset()
  }, [scene, rts, mode, away, player.reset])

  const stateId = lecture19State(scene, player.timeMs, durationMs, rts, mode, away)
  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const canvas =
    scene === 'hidden' ? (
      <HiddenCanvas timeMs={player.timeMs} durationMs={durationMs} rts={rts} />
    ) : scene === 'assoc' ? (
      <AssocCanvas timeMs={player.timeMs} durationMs={durationMs} mode={mode} />
    ) : (
      <MobileCanvas timeMs={player.timeMs} durationMs={durationMs} away={away} />
    )

  return (
    <PlayerShell
      title="隐藏终端、关联扫描与间接路由"
      caption={caption(scene, player.timeMs, durationMs, rts, mode, away)}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={canvas}
      events={events(scene, player.timeMs, durationMs, rts, mode, away)}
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
              { label: '隐藏终端', value: 'hidden' },
              { label: '关联扫描', value: 'assoc' },
              { label: '间接路由', value: 'mobile' },
            ]}
          />
          {scene === 'hidden' ? (
            <label>
              <Switch checked={rts} onChange={setRts} /> 启用 RTS/CTS
            </label>
          ) : null}
          {scene === 'assoc' ? (
            <Segmented
              value={mode}
              onChange={(value) => setMode(value as AssocMode)}
              options={[
                { label: '被动扫描', value: 'passive' },
                { label: '主动扫描', value: 'active' },
              ]}
            />
          ) : null}
          {scene === 'mobile' ? (
            <label>
              <Switch checked={away} onChange={setAway} /> 主机已离开归属网络
            </label>
          ) : null}
        </div>
      }
    />
  )
}
