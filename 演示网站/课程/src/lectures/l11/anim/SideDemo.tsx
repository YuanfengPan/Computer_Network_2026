import { useEffect, useState } from 'react'
import { Switch, Space, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { dccpDuration, dccpScene, mptcpDuration, mptcpScene } from './sideScene'

const { Text } = Typography

function PacketSvg({
  leftState,
  rightState,
  packets,
}: {
  leftState: string
  rightState: string
  packets: { id: string; label: string; x: number; y: number; visible: boolean; lost?: boolean }[]
}) {
  return (
    <svg viewBox="0 0 720 240" role="img" aria-label="子流或连接动画">
      <rect x="16" y="20" width="150" height="70" rx="8" fill="#e6f4ff" stroke="#1677ff" />
      <rect x="554" y="20" width="150" height="70" rx="8" fill="#f6ffed" stroke="#389e0d" />
      <text className="lecture-svg-label" x="91" y="50" textAnchor="middle">
        客户
      </text>
      <text className="lecture-svg-small" x="91" y="74" textAnchor="middle">
        {leftState}
      </text>
      <text className="lecture-svg-label" x="629" y="50" textAnchor="middle">
        服务器
      </text>
      <text className="lecture-svg-small" x="629" y="74" textAnchor="middle">
        {rightState}
      </text>
      {packets
        .filter((packet) => packet.visible)
        .map((packet) => (
          <g key={packet.id} data-packet-x={packet.x.toFixed(2)}>
            <rect x={packet.x - 78} y={packet.y} width="156" height="26" rx="6" fill={packet.lost ? '#fff1f0' : '#fff7e6'} stroke="#d48806" />
            <text className="lecture-svg-small" x={packet.x} y={packet.y + 18} textAnchor="middle">
              {packet.label}
            </text>
          </g>
        ))}
    </svg>
  )
}

export function DccpDemo() {
  const player = useTimelinePlayer(dccpDuration(), 200)
  const scene = dccpScene(player.timeMs)
  return (
    <PlayerShell
      title="DCCP 连接过程（了解，非考试重点）"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={<PacketSvg leftState={scene.leftState} rightState={scene.rightState} packets={scene.packets} />}
      events={scene.events}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
    />
  )
}

export function MptcpDemo({ onState }: { onState: (stateId: string) => void }) {
  const [failPath, setFailPath] = useState(false)
  const player = useTimelinePlayer(mptcpDuration(), 200)
  const scene = mptcpScene(failPath, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [failPath])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="MPTCP 子流（了解，非考试重点）"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={<PacketSvg leftState={scene.leftState} rightState={scene.rightState} packets={scene.packets} />}
      params={
        <Space>
          <Switch checked={failPath} onChange={setFailPath} />
          <Text onClick={() => setFailPath((value) => !value)}>让第一条子流中途失败</Text>
        </Space>
      }
      events={scene.events}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
    />
  )
}
