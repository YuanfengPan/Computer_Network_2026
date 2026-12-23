import { useEffect, useState } from 'react'
import { Slider, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { dctcpDuration, dctcpScene } from './dctcpScene'

const { Text } = Typography

export function DctcpDemo({ onState }: { onState: (stateId: string) => void }) {
  const [thresholdK, setK] = useState(12)
  const [classicTcp, setClassic] = useState(false)
  const player = useTimelinePlayer(dctcpDuration(), 200)
  const scene = dctcpScene({ thresholdK, classicTcp }, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [thresholdK, classicTcp])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="DCTCP：队列、ECN 标记与窗口"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <svg viewBox="0 0 720 320" role="img" aria-label="DCTCP 队列动画">
          <rect x="20" y="30" width="140" height="90" rx="8" fill="#e6f4ff" stroke="#1677ff" />
          <rect x="560" y="30" width="140" height="90" rx="8" fill="#f6ffed" stroke="#389e0d" />
          <text className="lecture-svg-label" x="90" y="70" textAnchor="middle">
            发送端
          </text>
          <text className="lecture-svg-label" x="630" y="70" textAnchor="middle">
            接收端
          </text>
          <text className="lecture-svg-small" x="90" y="96" textAnchor="middle">
            cwnd {scene.cwnd.toFixed(1)}
          </text>
          <rect x="250" y="150" width="220" height="70" rx="8" fill="#fff7e6" stroke="#d48806" />
          <text className="lecture-svg-label" x="360" y="180" textAnchor="middle">
            交换机队列 {scene.queue.toFixed(1)}
          </text>
          <text className="lecture-svg-small" x="360" y="204" textAnchor="middle">
            {scene.marking ? '正在 ECN 标记' : `阈值 K=${thresholdK}`}
          </text>
          {scene.packets
            .filter((packet) => packet.visible)
            .map((packet, index) => (
              <g key={packet.id} data-packet-x={packet.x.toFixed(2)}>
                <rect
                  x={packet.x}
                  y={40 + index * 28}
                  width="88"
                  height="24"
                  rx="4"
                  fill={packet.marked ? '#fff1f0' : '#ffffff'}
                  stroke={packet.marked ? '#cf1322' : '#595959'}
                />
                <text className="lecture-svg-small" x={packet.x + 44} y={57 + index * 28} textAnchor="middle">
                  {packet.label}
                </text>
              </g>
            ))}
          <rect x="250" y="240" width="220" height="18" fill="#f0f0f0" stroke="#8c8c8c" />
          <rect x="250" y="240" width={Math.min(220, scene.queue * 5.5)} height="18" fill={scene.marking ? '#ff7875' : '#69b1ff'} />
          <line x1={250 + thresholdK * 5.5} y1="234" x2={250 + thresholdK * 5.5} y2="264" stroke="#cf1322" strokeWidth="2" />
          <text className="lecture-svg-label" x="24" y="292">
            红线是阈值 K。队列条随时间移动。
          </text>
        </svg>
      }
      params={
        <Space orientation="vertical" style={{ width: '100%' }}>
          <Text>标记阈值 K = {thresholdK}</Text>
          <Slider min={6} max={24} value={thresholdK} onChange={setK} />
          <Space>
            <Switch checked={classicTcp} onChange={setClassic} />
            <Text onClick={() => setClassic((value) => !value)}>改用传统 TCP：等到丢包才减半</Text>
          </Space>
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
