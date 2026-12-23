import { useEffect, useState } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { streamDuration, streamScene, type StreamMode } from './streamScene'

const { Text } = Typography

export function StreamDemo({ onState }: { onState: (stateId: string) => void }) {
  const [mode, setMode] = useState<StreamMode>('tcp')
  const player = useTimelinePlayer(streamDuration(), 200)
  const scene = streamScene(mode, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [mode])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="多流复用：队头阻塞对照"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <svg viewBox="0 0 720 300" role="img" aria-label="多流动画">
          <text className="lecture-svg-label" x="24" y="28">
            {mode === 'tcp' ? '一条 TCP 连接上的多流' : '一条 QUIC 连接上的多 stream'}
          </text>
          {scene.packets
            .filter((packet) => packet.visible)
            .map((packet) => (
              <g key={packet.id} data-packet-x={packet.x.toFixed(2)}>
                <rect
                  x={packet.x - 54}
                  y={packet.y}
                  width="108"
                  height="26"
                  rx="6"
                  fill={packet.lost ? '#fff1f0' : '#f9f0ff'}
                  stroke={packet.lost ? '#cf1322' : '#722ed1'}
                />
                <text className="lecture-svg-small" x={packet.x} y={packet.y + 18} textAnchor="middle">
                  {packet.label}
                </text>
              </g>
            ))}
          <text className="lecture-svg-label" x="24" y="210">
            已交付 红 {scene.delivered.red}　绿 {scene.delivered.green}　蓝 {scene.delivered.blue}
          </text>
          <text className="lecture-svg-label" x="24" y="240">
            {scene.blocked ? '其他流正在等待丢失报文' : '未丢失的流可以继续交付'}
          </text>
          <rect x="24" y="256" width={40 + scene.delivered.red * 50} height="14" fill="#ff7875" />
          <rect x="200" y="256" width={40 + scene.delivered.green * 50} height="14" fill="#95de64" />
          <rect x="376" y="256" width={40 + scene.delivered.blue * 50} height="14" fill="#69b1ff" />
        </svg>
      }
      params={
        <div>
          <Text>默认先看 TCP 队头阻塞。切换到 QUIC 后，同样的丢包不再堵住其他流。</Text>
          <div style={{ marginTop: 8 }}>
            <Segmented
              value={mode}
              onChange={(value) => setMode(value as StreamMode)}
              options={[
                { label: 'TCP 多流复用', value: 'tcp' },
                { label: 'QUIC 多 stream', value: 'quic' },
              ]}
            />
          </div>
        </div>
      }
      events={scene.events}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
    />
  )
}
