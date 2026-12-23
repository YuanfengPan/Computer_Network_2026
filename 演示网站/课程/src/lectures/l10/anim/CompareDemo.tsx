import { useEffect, useState } from 'react'
import { Slider, Space, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { compareDuration, compareScene } from './compareScene'

const { Text } = Typography

function pathFor(points: { t: number; value: number }[], duration: number, maxW: number): string {
  return points
    .map((point) => {
      const x = 48 + (point.t / duration) * 640
      const y = 200 - (point.value / maxW) * 150
      return `${x},${y}`
    })
    .join(' ')
}

export function CompareDemo({ onState }: { onState: (stateId: string) => void }) {
  const [bandwidthMbps, setBandwidth] = useState(40)
  const [rttMs, setRtt] = useState(80)
  const player = useTimelinePlayer(compareDuration(), 200)
  const scene = compareScene({ bandwidthMbps, rttMs }, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [bandwidthMbps, rttMs])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  const visible = scene.points.filter((point) => point.t <= scene.cursorT)
  const maxW = Math.max(scene.bdp * 1.6, scene.reno, scene.cubic, scene.bbr, 8)
  const cursorX = 48 + (scene.cursorT / scene.durationMs) * 640

  return (
    <PlayerShell
      title="同一瓶颈上的 Reno、CUBIC 与 BBR"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <svg viewBox="0 0 720 340" role="img" aria-label="拥塞窗口对比曲线">
          <text className="lecture-svg-label" x="24" y="24">
            窗口随时间变化。蓝 Reno，绿 CUBIC，橙 BBR
          </text>
          <polyline points={pathFor(visible.map((p) => ({ t: p.t, value: p.reno })), scene.durationMs, maxW)} fill="none" stroke="#1677ff" strokeWidth="3" />
          <polyline points={pathFor(visible.map((p) => ({ t: p.t, value: p.cubic })), scene.durationMs, maxW)} fill="none" stroke="#389e0d" strokeWidth="3" />
          <polyline points={pathFor(visible.map((p) => ({ t: p.t, value: p.bbr })), scene.durationMs, maxW)} fill="none" stroke="#d48806" strokeWidth="3" />
          <line x1={cursorX} y1="40" x2={cursorX} y2="210" stroke="#102a43" strokeWidth="2" />
          <text className="lecture-svg-label" x="24" y="240">
            Reno {scene.reno.toFixed(1)}　CUBIC {scene.cubic.toFixed(1)}　BBR {scene.bbr.toFixed(1)}
          </text>
          <text className="lecture-svg-label" x="24" y="268">
            BDP {scene.bdp}　Reno 队列 {scene.renoQueue.toFixed(1)}　BBR 队列 {scene.bbrQueue.toFixed(1)}
          </text>
          <rect x="24" y="284" width={Math.min(300, scene.renoQueue * 12)} height="16" fill="#91caff" />
          <rect x="360" y="284" width={Math.min(300, Math.max(4, scene.bbrQueue * 12))} height="16" fill="#ffd591" />
          <text className="lecture-svg-small" x="24" y="322">
            左：Reno 队列　右：BBR 队列
          </text>
        </svg>
      }
      params={
        <Space orientation="vertical" style={{ width: '100%' }}>
          <Text>瓶颈带宽 {bandwidthMbps} Mb/s</Text>
          <Slider min={10} max={100} value={bandwidthMbps} onChange={setBandwidth} />
          <Text>往返时延 {rttMs} ms</Text>
          <Slider min={20} max={200} value={rttMs} onChange={setRtt} />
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
