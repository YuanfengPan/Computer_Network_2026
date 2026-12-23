import { useEffect } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { CHECKSUM_DURATION_MS, checksumView, type ChecksumFault, type ChecksumScene } from './checksumModel'

const { Text } = Typography

export function ChecksumDemo({
  scene,
  fault,
  onScene,
  onFault,
  onState,
}: {
  scene: ChecksumScene
  fault: ChecksumFault
  onScene: (scene: ChecksumScene) => void
  onFault: (fault: ChecksumFault) => void
  onState: (stateId: string) => void
}) {
  const player = useTimelinePlayer(CHECKSUM_DURATION_MS, 200)
  const view = checksumView(player.timeMs, scene, fault)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, fault])

  const rowHeight = 52
  const height = Math.max(430, 90 + view.rows.length * rowHeight + 70)

  return (
    <PlayerShell
      title="UDP 校验和：逐步相加与进位回卷"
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
          viewBox={`0 0 720 ${height}`}
          width={720}
          height={height}
          role="img"
          aria-label="校验和计算动画"
          data-demo-state={view.stateId}
          data-time-ms={Math.round(player.timeMs)}
        >
          <rect x="0" y="0" width="720" height={height} fill="#f7fbff" />
          <text x="16" y="32" fontSize="18" fontWeight="700" fill="#0f3d68">
            {view.title}
          </text>
          <text x="16" y="58" fontSize="15" fill="#1f1f1f">
            进位：{view.carryNote} · 结果：{view.resultNote}
          </text>
          {view.rows.map((row, index) => {
            const y = 78 + index * rowHeight
            return (
              <g key={`${row.label}-${index}`}>
                <text x="16" y={y + 18} fontSize="14" fill="#1f1f1f">
                  {row.label}
                </text>
                <text
                  x="16"
                  y={y + 40}
                  fontSize="16"
                  fontFamily="ui-monospace, SFMono-Regular, Menlo, monospace"
                  fill="#0f3d68"
                >
                  {row.bits}
                </text>
                <text x="360" y={y + 40} fontSize="14" fill="#434343">
                  {row.note}
                </text>
              </g>
            )
          })}
          <text x="16" y={height - 28} fontSize="14" fill="#434343">
            时刻 {(player.timeMs / 1000).toFixed(1)} 秒。暂停后当前和与比特串停在这一步。
          </text>
        </svg>
      }
      params={
        <div className="l07-controls">
          <Text>例子</Text>
          <Segmented
            value={scene}
            options={[
              { label: '课件两数相加', value: 'slide' },
              { label: 'UDP 伪首部', value: 'udp' },
            ]}
            onChange={(value) => onScene(value as ChecksumScene)}
          />
          <Text>故障</Text>
          <Segmented
            value={fault}
            options={[
              { label: '无差错', value: 'none' },
              { label: '地址错误', value: 'bit-flip' },
              { label: '成对翻转', value: 'paired-flip' },
              { label: '关闭校验', value: 'skip' },
            ]}
            onChange={(value) => onFault(value as ChecksumFault)}
          />
        </div>
      }
    />
  )
}
