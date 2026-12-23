import { useEffect, useState } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { quicHandshakeDuration, quicHandshakeScene, type HsMode } from './handshakeScene'

const { Text } = Typography

export function HandshakeDemo({ onState }: { onState: (stateId: string) => void }) {
  const [mode, setMode] = useState<HsMode>('tcp-tls')
  const player = useTimelinePlayer(quicHandshakeDuration(mode), 200)
  const scene = quicHandshakeScene(mode, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [mode])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="握手往返：TCP+TLS、初步优化与 QUIC"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <svg viewBox="0 0 720 280" role="img" aria-label="握手报文动画">
          <rect x="16" y="24" width="140" height="80" rx="8" fill="#e6f4ff" stroke="#1677ff" />
          <rect x="564" y="24" width="140" height="80" rx="8" fill="#f6ffed" stroke="#389e0d" />
          <text className="lecture-svg-label" x="86" y="70" textAnchor="middle">
            客户
          </text>
          <text className="lecture-svg-label" x="634" y="70" textAnchor="middle">
            服务器
          </text>
          {scene.packets
            .filter((packet) => packet.visible)
            .map((packet) => (
              <g key={packet.id} data-packet-x={packet.x.toFixed(2)}>
                <rect x={packet.x - 70} y={packet.y} width="140" height="26" rx="6" fill="#fff7e6" stroke="#d48806" />
                <text className="lecture-svg-small" x={packet.x} y={packet.y + 18} textAnchor="middle">
                  {packet.label}
                </text>
              </g>
            ))}
          <text className="lecture-svg-label" x="24" y="230">
            已完成往返 {scene.rttDone} / {scene.rttNeed}
          </text>
          <rect x="24" y="242" width="300" height="16" fill="#f0f0f0" stroke="#8c8c8c" />
          <rect x="24" y="242" width={300 * (scene.rttDone / scene.rttNeed)} height="16" fill="#1677ff" />
        </svg>
      }
      params={
        <div>
          <Text>切换建连方式后，报文次数和往返数会改变。</Text>
          <div style={{ marginTop: 8 }}>
            <Segmented
              value={mode}
              onChange={(value) => setMode(value as HsMode)}
              options={[
                { label: 'TCP+TLS 3 RTT', value: 'tcp-tls' },
                { label: '初步优化 2 RTT', value: 'opt' },
                { label: 'QUIC 1 RTT', value: 'quic' },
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
