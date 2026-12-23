import { useEffect, useMemo, useState } from 'react'
import { Segmented, Slider, Table, Tag } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { eventsUpTo, lerp, segment } from './motion'

type Scene = 'tunnel' | 'mpls' | 'bucket'

export function EnhanceDemo({ onState }: { onState: (state: string) => void }) {
  const [scene, setScene] = useState<Scene>('mpls')
  const [tokenRate, setTokenRate] = useState(2)
  const durationMs = scene === 'bucket' ? 16000 : 14000
  const player = useTimelinePlayer(durationMs, 200)
  const timeMs = player.timeMs

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, tokenRate, durationMs])

  const tokens = Math.min(8, (timeMs / 1000) * tokenRate * 0.35)
  const leakLevel = Math.max(0, 6 - timeMs / 2500)
  const burstAllowed = tokens >= 6

  const stateId = useMemo(() => {
    if (scene === 'tunnel') {
      if (timeMs >= 11000) return 'l16-tunnel-exit'
      if (timeMs >= 4000) return 'l16-tunneled'
      return 'l16-tunnel-enter'
    }
    if (scene === 'mpls') {
      if (timeMs >= 12000) return 'l16-label-pop'
      if (timeMs >= 10000) return 'l16-label-1039'
      if (timeMs >= 7000) return 'l16-label-swap'
      if (timeMs >= 3000) return 'l16-label-push'
      return 'l16-mpls-start'
    }
    if (timeMs >= 12000) return burstAllowed ? 'l16-token-burst' : 'l16-token-wait'
    return 'l16-bucket-fill'
  }, [burstAllowed, scene, timeMs])

  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const label =
    timeMs < 3000 ? '无标签' : timeMs < 7000 ? '1024' : timeMs < 10000 ? '1029' : timeMs < 12000 ? '1039' : '已去掉标签'

  const caption = (() => {
    if (scene === 'tunnel') {
      if (timeMs < 3500) return 'IPv6 分组从 A 发往 F，源和目的仍是 IPv6 地址。'
      if (timeMs < 10000) return '隧道入口 B 把 IPv6 分组封装进 IPv4，外层源为 B、目的为 E，穿过 IPv4 网络。'
      return '隧道出口 E 解封装，F 重新看到原来的 IPv6 分组。'
    }
    if (scene === 'mpls') {
      if (timeMs < 3000) return '普通 IP 分组进入 MPLS 域。'
      if (timeMs < 7000) return '入口路由器加上标签 1024。标签只在相邻 LSR 之间有意义。'
      if (timeMs < 10000) return '中间路由器把入标签 1024 换成出标签 1029，并改从下一接口发出。'
      if (timeMs < 12000) return '下一跳继续交换标签，出标签变为 1039。'
      return '出口路由器去掉标签，后续按普通 IP 转发。'
    }
    return `令牌桶按速率 ${tokenRate} 积累令牌，当前约 ${tokens.toFixed(1)} 个。漏桶则以近似恒定速率流出。令牌足够时才允许突发通过。`
  })()

  const events =
    scene === 'tunnel'
      ? eventsUpTo(timeMs, [
          { at: 400, id: 'u1', text: 'IPv6 分组离开 A，目的 F' },
          { at: 3800, id: 'u2', text: 'B 封装：IPv6 放入 IPv4，外层目的 E' },
          { at: 10000, id: 'u3', text: 'E 解封装，恢复 IPv6 分组' },
        ])
      : scene === 'mpls'
        ? eventsUpTo(timeMs, [
            { at: 400, id: 'm1', text: 'IP 分组到达 MPLS 入口' },
            { at: 3200, id: 'm2', text: '入口压入标签 1024' },
            { at: 7200, id: 'm3', text: '中间交换标签 1024 → 1029' },
            { at: 10200, id: 'm4', text: '继续交换标签为 1039' },
            { at: 12200, id: 'm5', text: '出口弹出标签' },
          ])
        : eventsUpTo(timeMs, [
            { at: 200, id: 'b1', text: '令牌开始按设定速率积累' },
            { at: 4000, id: 'b2', text: '漏桶持续以近似恒定速率流出' },
            { at: 12000, id: 'b3', text: burstAllowed ? '令牌足够，允许一次突发输出' : '令牌不足，突发被挡住' },
          ])

  const mplsRows = [
    { key: '1', inn: timeMs >= 3000 && timeMs < 7000 ? '1024' : timeMs >= 7000 && timeMs < 10000 ? '1029' : timeMs >= 10000 && timeMs < 12000 ? '1039' : '—', out: label },
  ]

  return (
    <PlayerShell
      title="IPv6 隧道、MPLS 标签交换与流量整形"
      caption={caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <div style={{ display: 'grid', gap: 8 }}>
          <Segmented
            value={scene}
            onChange={(value) => setScene(value as Scene)}
            options={[
              { label: 'IPv6 隧道', value: 'tunnel' },
              { label: 'MPLS', value: 'mpls' },
              { label: '漏桶与令牌桶', value: 'bucket' },
            ]}
          />
          {scene === 'bucket' ? (
            <div>
              <div>令牌产生速率 {tokenRate}</div>
              <Slider min={1} max={4} value={tokenRate} onChange={setTokenRate} />
            </div>
          ) : null}
        </div>
      }
      events={events}
      canvas={
        <div>
          <svg viewBox="0 0 720 340" width={720} height={340} role="img" aria-label="网络层增强技术过程" data-demo-state={stateId}>
            <rect x="8" y="8" width="704" height="324" rx="10" fill="#f8f5f1" stroke="#d2c2b0" />
            {scene === 'tunnel' ? (
              <>
                {['A IPv6', 'B 入口', 'C/D IPv4', 'E 出口', 'F IPv6'].map((name, index) => (
                  <g key={name}>
                    <rect x={20 + index * 140} y="50" width="120" height="56" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={32 + index * 140} y="84" fontSize="15" fontWeight="700">{name}</text>
                  </g>
                ))}
                <g transform={`translate(${lerp(40, 560, segment(timeMs, 400, 13000))} ${timeMs >= 4000 && timeMs < 10500 ? 180 : 140})`}>
                  <rect width="150" height="52" rx="6" fill={timeMs >= 4000 && timeMs < 10500 ? '#ffe8b0' : '#d6e8ff'} stroke="#0f3d68" />
                  <text x="8" y="22" fontSize="14" fontWeight="700">{timeMs >= 4000 && timeMs < 10500 ? 'IPv6 in IPv4' : 'IPv6 分组'}</text>
                  <text x="8" y="40" fontSize="13">{timeMs >= 4000 && timeMs < 10500 ? '外层 B → E' : '源 A 目的 F'}</text>
                </g>
              </>
            ) : null}
            {scene === 'mpls' ? (
              <>
                {['入口 RTA', 'RTB', 'RTC', '出口 RTD'].map((name, index) => (
                  <g key={name}>
                    <rect x={24 + index * 174} y="48" width="150" height="56" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={40 + index * 174} y="82" fontSize="15" fontWeight="700">{name}</text>
                  </g>
                ))}
                <g transform={`translate(${lerp(30, 540, segment(timeMs, 400, 13200))} 150)`}>
                  <rect width="150" height="56" rx="6" fill="#d9f2d0" stroke="#0f3d68" />
                  <text x="8" y="22" fontSize="14" fontWeight="700">{label === '无标签' || label === '已去掉标签' ? label : `标签 ${label}`}</text>
                  <text x="8" y="42" fontSize="13">目的 10.2.0.0/24</text>
                </g>
              </>
            ) : null}
            {scene === 'bucket' ? (
              <>
                <text x="40" y="48" fontSize="16" fontWeight="700">令牌桶</text>
                <rect x="40" y="64" width="80" height="180" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <rect x="44" y={240 - tokens * 20} width="72" height={tokens * 20} fill="#7eb6e8" />
                <text x="40" y="268" fontSize="14">令牌 {tokens.toFixed(1)}</text>
                <text x="220" y="48" fontSize="16" fontWeight="700">漏桶</text>
                <rect x="220" y="64" width="80" height="180" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <rect x="224" y={240 - leakLevel * 24} width="72" height={Math.max(0, leakLevel) * 24} fill="#e0b36a" />
                <text x="220" y="268" fontSize="14">存量 {leakLevel.toFixed(1)}</text>
                {timeMs >= 12000 && burstAllowed ? (
                  <g transform={`translate(${lerp(340, 560, segment(timeMs, 12000, 15500))} 140)`}>
                    <rect width="120" height="44" rx="6" fill="#d9f2d0" stroke="#0f3d68" />
                    <text x="8" y="27" fontSize="14" fontWeight="700">突发输出</text>
                  </g>
                ) : null}
                {timeMs >= 12000 && !burstAllowed ? (
                  <text x="340" y="160" fontSize="16" fontWeight="700" fill="#8a1c1c">令牌不足，突发被挡住</text>
                ) : null}
                <g transform={`translate(${lerp(320, 560, (timeMs / 16000) % 1)} 230)`}>
                  <rect width="90" height="36" rx="6" fill="#ffe8b0" stroke="#0f3d68" />
                  <text x="8" y="23" fontSize="14">漏桶匀速</text>
                </g>
              </>
            ) : null}
          </svg>
          {scene === 'mpls' ? (
            <div style={{ marginTop: 8 }}>
              <Tag>标签随每一跳交换而改变</Tag>
              <Table
                size="small"
                pagination={false}
                dataSource={mplsRows}
                columns={[
                  { title: '当前入标签', dataIndex: 'inn' },
                  { title: '画面上的标签', dataIndex: 'out' },
                ]}
              />
            </div>
          ) : null}
        </div>
      }
    />
  )
}
