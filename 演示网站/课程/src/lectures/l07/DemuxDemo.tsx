import { useEffect } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { DEMUX_DURATION_MS, demuxView, type DemuxMode, type DestPort } from './demuxModel'

const { Text } = Typography

export function DemuxDemo({
  mode,
  destPort,
  sameClientPort,
  onMode,
  onDestPort,
  onSameClientPort,
  onState,
}: {
  mode: DemuxMode
  destPort: DestPort
  sameClientPort: boolean
  onMode: (mode: DemuxMode) => void
  onDestPort: (port: DestPort) => void
  onSameClientPort: (value: boolean) => void
  onState: (stateId: string) => void
}) {
  const player = useTimelinePlayer(DEMUX_DURATION_MS, 200)
  const view = demuxView(player.timeMs, mode, destPort, sameClientPort)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, destPort, sameClientPort])

  return (
    <PlayerShell
      title="复用与分用：改目的端口，看报文进入哪个套接字"
      caption={view.caption}
      playing={player.playing}
      canStep
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      events={view.events.map((item) => ({ id: item.id, text: item.text }))}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      canvas={
        <svg
          viewBox="0 0 720 430"
          width={720}
          height={430}
          role="img"
          aria-label="复用与分用动画"
          data-demo-state={view.stateId}
          data-time-ms={Math.round(player.timeMs)}
        >
          <rect x="0" y="0" width="720" height="430" fill="#f7fbff" />
          <rect x="12" y="20" width="190" height="280" rx="10" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
          <text x="107" y="48" textAnchor="middle" fontSize="17" fontWeight="700" fill="#0f3d68">
            发送主机
          </text>
          <text x="28" y="80" fontSize="15" fill="#1f1f1f">
            进程 P4 端口 9157
          </text>
          <text x="28" y="108" fontSize="15" fill="#1f1f1f">
            进程 P1 端口 5775
          </text>
          <text x="28" y="150" fontSize="14" fill="#434343">
            {view.senderNote}
          </text>
          <text x="28" y="186" fontSize="14" fill="#434343">
            源端口写在报文标签左侧
          </text>
          <rect x="210" y="70" width="290" height="180" rx="8" fill="#eef5fb" stroke="#91a8bf" />
          <text x="355" y="96" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            网络
          </text>
          {view.packets.map((packet) => (
            <g key={packet.id} data-packet-id={packet.id} data-packet-x={packet.x.toFixed(2)}>
              <rect
                x={packet.x - 66}
                y={packet.y - 15}
                width="132"
                height="28"
                rx="6"
                fill={packet.dropped ? '#fff1f0' : '#fff7e6'}
                stroke={packet.dropped ? '#cf1322' : '#0f3d68'}
              />
              <text x={packet.x} y={packet.y + 4} textAnchor="middle" fontSize="14" fontWeight="700" fill="#1f1f1f">
                {packet.label}
              </text>
            </g>
          ))}
          {view.sockets.map((socket, index) => {
            const y = 20 + index * 96
            return (
              <g key={socket.id}>
                <rect
                  x="516"
                  y={y}
                  width="192"
                  height="86"
                  rx="8"
                  fill={socket.active ? '#f6ffed' : '#fff'}
                  stroke={socket.active ? '#389e0d' : '#0f3d68'}
                  strokeWidth="2"
                />
                <text x="528" y={y + 26} fontSize="15" fontWeight="700" fill="#1f1f1f">
                  {socket.title}
                </text>
                <text x="528" y={y + 50} fontSize="15" fill="#1f1f1f">
                  {socket.portLabel}
                </text>
                <text x="528" y={y + 72} fontSize="14" fill="#434343">
                  {socket.status}
                </text>
              </g>
            )
          })}
          <text x="16" y="330" fontSize="15" fill="#1f1f1f">
            时刻 {(player.timeMs / 1000).toFixed(1)} 秒 · {mode === 'udp' ? `目的端口 ${destPort}` : 'TCP 端口 80'}
          </text>
          <text x="16" y="356" fontSize="14" fill="#434343">
            绿色边框加文字“收到”表示交付成功；丢弃的报文带 ×。
          </text>
          <text x="16" y="382" fontSize="14" fill="#434343">
            两个在途报文上下分开，暂停后停在当前横坐标。
          </text>
          <text x="16" y="408" fontSize="14" fill="#434343">
            窄屏请左右滑动，端口号和套接字名称保持可读。
          </text>
        </svg>
      }
      params={
        <div className="l07-controls">
          <Text>协议</Text>
          <Segmented
            value={mode}
            options={[
              { label: 'UDP 分用', value: 'udp' },
              { label: 'TCP 分用', value: 'tcp' },
            ]}
            onChange={(value) => onMode(value as DemuxMode)}
          />
          {mode === 'udp' ? (
            <>
              <Text>目的端口</Text>
              <Segmented
                value={String(destPort)}
                options={[
                  { label: '5775', value: '5775' },
                  { label: '6428', value: '6428' },
                  { label: '9157', value: '9157' },
                  { label: '9999', value: '9999' },
                ]}
                onChange={(value) => onDestPort(Number(value) as DestPort)}
              />
            </>
          ) : (
            <>
              <Text>客户 B 源端口</Text>
              <Segmented
                value={sameClientPort ? 'same' : 'diff'}
                options={[
                  { label: '5775，与 A 不同', value: 'diff' },
                  { label: '9157，与 A 相同', value: 'same' },
                ]}
                onChange={(value) => onSameClientPort(value === 'same')}
              />
            </>
          )}
        </div>
      }
    />
  )
}
