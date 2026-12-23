import { useEffect } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { socketDuration, socketView, type SocketFault, type SocketMode } from './socketModel'

const { Text } = Typography

const MODE_OPTIONS = [
  { label: 'UDP 回音', value: 'udp' },
  { label: 'TCP 回音', value: 'tcp' },
]

const FAULT_OPTIONS: Record<SocketMode, { label: string; value: SocketFault }[]> = {
  udp: [
    { label: '正常 bind', value: 'none' },
    { label: '服务器不 bind', value: 'server-unbound' },
  ],
  tcp: [
    { label: '正常监听', value: 'none' },
    { label: '未 listen 就连接', value: 'connect-before-listen' },
    { label: '第二个客户', value: 'second-client' },
  ],
}

function toneFill(tone: string): string {
  if (tone === 'reply') return '#d9f7be'
  if (tone === 'control') return '#e6f4ff'
  if (tone === 'drop') return '#fff1f0'
  return '#fff7e6'
}

function SocketCanvas({
  timeMs,
  mode,
  fault,
}: {
  timeMs: number
  mode: SocketMode
  fault: SocketFault
}) {
  const view = socketView(timeMs, mode, fault)
  return (
    <svg
      viewBox="0 0 720 430"
      width={720}
      height={430}
      role="img"
      aria-label="套接字调用顺序动画"
      data-demo-state={view.stateId}
      data-time-ms={Math.round(timeMs)}
    >
      <rect x="0" y="0" width="720" height="430" fill="#f7fbff" />
      <rect x="12" y="16" width="220" height="250" rx="10" fill="#ffffff" stroke="#0f3d68" strokeWidth="2" />
      <rect x="488" y="16" width="220" height="250" rx="10" fill="#ffffff" stroke="#0f3d68" strokeWidth="2" />
      <rect x="248" y="108" width="224" height="150" rx="8" fill="#eef5fb" stroke="#91a8bf" />
      <text x="122" y="42" textAnchor="middle" fontSize="18" fontWeight="700" fill="#0f3d68">
        {view.client.title}
      </text>
      <text x="598" y="42" textAnchor="middle" fontSize="18" fontWeight="700" fill="#0f3d68">
        {view.server.title}
      </text>
      <text x="28" y="72" fontSize="15" fill="#1f1f1f">
        当前调用：{view.client.call}
      </text>
      <text x="504" y="72" fontSize="15" fill="#1f1f1f">
        当前调用：{view.server.call}
      </text>
      <text x="28" y="98" fontSize="15" fill="#1f1f1f">
        状态：{view.client.status}
      </text>
      <text x="504" y="98" fontSize="15" fill="#1f1f1f">
        状态：{view.server.status}
      </text>
      <text x="28" y="124" fontSize="15" fill="#1f1f1f">
        描述符：{view.client.fd}
      </text>
      <text x="504" y="124" fontSize="15" fill="#1f1f1f">
        描述符：{view.server.fd}
      </text>
      <text x="28" y="150" fontSize="15" fill="#1f1f1f">
        端口：{view.client.port}
      </text>
      <text x="504" y="150" fontSize="15" fill="#1f1f1f">
        端口：{view.server.port}
      </text>
      <text x="28" y="178" fontSize="14" fill="#434343">
        {view.client.detail}
      </text>
      <text x="504" y="178" fontSize="14" fill="#434343">
        {view.server.detail}
      </text>
      <text x="360" y="132" textAnchor="middle" fontSize="15" fontWeight="700" fill="#0f3d68">
        网络
      </text>
      <text x="360" y="248" textAnchor="middle" fontSize="13" fill="#434343">
        {mode === 'udp' ? 'UDP 数据报' : 'TCP 连接上的报文'}
      </text>
      {view.packets.map((item) => (
        <g key={item.id} data-packet-id={item.id} data-packet-x={item.x.toFixed(2)}>
          <rect
            x={item.x - 74}
            y={item.y - 16}
            width="148"
            height="30"
            rx="6"
            fill={toneFill(item.tone)}
            stroke={item.dropped ? '#cf1322' : '#0f3d68'}
          />
          <text x={item.x} y={item.y + 4} textAnchor="middle" fontSize="14" fontWeight="700" fill="#1f1f1f">
            {item.label}
          </text>
        </g>
      ))}
      <text x="16" y="292" fontSize="15" fill="#1f1f1f">
        时刻 {(timeMs / 1000).toFixed(1)} 秒 · 状态 {view.stateId}
      </text>
      <text x="16" y="318" fontSize="14" fill="#434343">
        颜色之外还用文字标明调用、描述符、端口和报文是否丢弃。
      </text>
      <text x="16" y="344" fontSize="14" fill="#434343">
        {mode === 'udp'
          ? 'UDP：socket → bind → recvfrom / sendto。客户通常不 bind。'
          : 'TCP：socket → bind → listen → accept；客户 connect 后再 read / write。'}
      </text>
      <text x="16" y="370" fontSize="14" fill="#434343">
        暂停后，报文位置、阻塞状态和当前调用都停在这一刻。
      </text>
      <text x="16" y="396" fontSize="14" fill="#434343">
        窄屏请左右滑动本画布，标签保持可读大小。
      </text>
    </svg>
  )
}

export function SocketDemo({
  mode,
  fault,
  onMode,
  onFault,
  onState,
}: {
  mode: SocketMode
  fault: SocketFault
  onMode: (mode: SocketMode) => void
  onFault: (fault: SocketFault) => void
  onState: (stateId: string) => void
}) {
  const durationMs = socketDuration(mode, fault)
  const player = useTimelinePlayer(durationMs, 200)
  const view = socketView(player.timeMs, mode, fault)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // 切换协议或故障后回到同一初始画面。
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, fault])

  return (
    <PlayerShell
      title="回音服务的套接字调用顺序"
      caption={view.caption}
      playing={player.playing}
      canStep
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={<SocketCanvas timeMs={player.timeMs} mode={mode} fault={fault} />}
      events={view.events.map((item) => ({ id: item.id, text: item.text }))}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <div className="l06-controls">
          <Text>协议</Text>
          <Segmented
            value={mode}
            options={MODE_OPTIONS}
            onChange={(value) => {
              const next = value as SocketMode
              onMode(next)
              onFault('none')
            }}
          />
          <Text>过程</Text>
          <Segmented
            value={fault}
            options={FAULT_OPTIONS[mode]}
            onChange={(value) => onFault(value as SocketFault)}
          />
        </div>
      }
    />
  )
}
