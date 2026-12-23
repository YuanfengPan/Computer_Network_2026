import { useEffect, useMemo, useState } from 'react'
import { Radio, Segmented, Space, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { HostsCanvas } from './HostsCanvas'
import { congestionDuration, congestionScene, type CcLoss, type CcVariant } from './congestionScene'

const { Text } = Typography

export function CongestionDemo({ onState }: { onState: (stateId: string) => void }) {
  const [variant, setVariant] = useState<CcVariant>('reno')
  const [loss, setLoss] = useState<CcLoss>('dupack')
  const durationMs = congestionDuration(variant, loss)
  const player = useTimelinePlayer(durationMs, 200)
  const scene = congestionScene(variant, loss, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [variant, loss])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  const chart = useMemo(() => {
    const maxT = Math.max(durationMs, 1)
    const maxW = Math.max(8, ...scene.points.map((point) => point.cwnd))
    const coords = scene.points.map((point) => {
      const x = 40 + (point.t / maxT) * 640
      const y = 150 - (point.cwnd / maxW) * 110
      return `${x},${y}`
    })
    const visible = scene.points.filter((point) => point.t <= player.timeMs)
    const last = visible.at(-1) ?? scene.points[0]
    const cursorX = 40 + (player.timeMs / maxT) * 640
    const cursorY = 150 - ((last?.cwnd ?? 1) / maxW) * 110
    return { coords: coords.join(' '), cursorX, cursorY, maxW }
  }, [durationMs, player.timeMs, scene.points])

  const barWidth = Math.min(280, scene.cwnd * 22)

  return (
    <PlayerShell
      title="拥塞控制：cwnd 随时间变化"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <div>
          <HostsCanvas
            leftTitle="发送方"
            rightTitle="接收方"
            leftState={scene.phase}
            rightState="按序确认"
            leftNote={`cwnd ${scene.cwnd} MSS`}
            rightNote={`ssthresh ${scene.ssthresh}`}
            packets={scene.packets}
            timerText={scene.timerText}
            timerRatio={scene.timerRatio}
            footer={`${variant === 'reno' ? 'Reno' : 'Tahoe'} · 当前 cwnd = ${scene.cwnd} MSS`}
          />
          <svg viewBox="0 0 720 190" role="img" aria-label="拥塞窗口曲线" style={{ width: 720, height: 'auto' }}>
            <text className="lecture-svg-label" x="24" y="24">
              cwnd 曲线，竖线随播放时刻移动
            </text>
            <polyline points={chart.coords} fill="none" stroke="#d9d9d9" strokeWidth="2" />
            <line x1={chart.cursorX} y1="36" x2={chart.cursorX} y2="160" stroke="#1677ff" strokeWidth="2" />
            <circle cx={chart.cursorX} cy={chart.cursorY} r="6" fill="#1677ff" />
            <text className="lecture-svg-label" x={Math.min(620, chart.cursorX + 8)} y={Math.max(48, chart.cursorY - 8)}>
              {scene.cwnd}
            </text>
            <text className="lecture-svg-small" x="24" y="178">
              窗口条
            </text>
            <rect x="90" y="164" width="280" height="16" fill="#f0f0f0" stroke="#8c8c8c" />
            <rect x="90" y="164" width={barWidth} height="16" fill="#69b1ff" />
            <text className="lecture-svg-label" x="384" y="178">
              {scene.cwnd} MSS
            </text>
          </svg>
        </div>
      }
      params={
        <Space orientation="vertical">
          <Segmented
            value={variant}
            options={[
              { label: 'TCP Reno', value: 'reno' },
              { label: 'TCP Tahoe', value: 'tahoe' },
            ]}
            onChange={(value) => setVariant(value as CcVariant)}
          />
          <Radio.Group value={loss} onChange={(event) => setLoss(event.target.value as CcLoss)}>
            <Radio value="dupack">注入：3 个重复 ACK</Radio>
            <Radio value="timeout">注入：超时</Radio>
            <Radio value="none">不注入丢包</Radio>
          </Radio.Group>
          <Text>切换 Tahoe / Reno 或丢包类型后，后续窗口变化会跟着改变。</Text>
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
