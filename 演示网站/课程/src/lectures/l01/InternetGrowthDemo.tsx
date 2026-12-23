import { useEffect, useMemo, useState } from 'react'
import { Segmented, Switch, Space, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import {
  INTERNET_DURATION_MS,
  internetFrame,
  type InternetScene,
} from './internetModel'

const { Text } = Typography

export function InternetGrowthDemo({
  onStateChange,
}: {
  onStateChange?: (stateId: string, hint: string) => void
}) {
  const player = useTimelinePlayer(INTERNET_DURATION_MS, 250)
  const [scene, setScene] = useState<InternetScene>('global')
  const [highlightEarly, setHighlightEarly] = useState(true)
  const frame = useMemo(() => internetFrame(player.timeMs, scene), [player.timeMs, scene])

  useEffect(() => {
    onStateChange?.(frame.stateId, `${frame.clockLabel} · ${frame.caption}`)
  }, [frame.caption, frame.clockLabel, frame.stateId, onStateChange])

  const events = useMemo(() => {
    const items = []
    if (player.timeMs > 0) items.push({ id: 'start', text: `开始播放，${frame.clockLabel}` })
    for (const node of frame.nodes) {
      if (node.visible) items.push({ id: node.id, text: `${node.year} 年节点出现：${node.label}` })
    }
    return items
  }, [frame.clockLabel, frame.nodes, player.timeMs])

  const nodeById = useMemo(() => new Map(frame.nodes.map((node) => [node.id, node])), [frame.nodes])

  return (
    <PlayerShell
      title="互联网从少数节点扩展"
      caption={frame.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      events={events}
      params={
        <Space orientation="vertical" style={{ width: '100%' }}>
          <Segmented
            value={scene}
            onChange={(value) => setScene(value as InternetScene)}
            options={[
              { label: '全球主干', value: 'global' },
              { label: '中国接入', value: 'china' },
            ]}
          />
          <Space>
            <Switch checked={highlightEarly} onChange={setHighlightEarly} />
            <Text>高亮最早出现的节点</Text>
          </Space>
        </Space>
      }
      canvas={
        <svg viewBox="0 0 720 380" role="img" aria-label="互联网节点扩展动画" data-demo="internet-growth">
          <rect x="0" y="0" width="720" height="380" fill="#f7fbff" />
          <text x="16" y="28" fontSize="18" fill="#0f3d68" data-clock="year">
            {frame.clockLabel}
          </text>
          <text x="16" y="52" fontSize="15" fill="#35506b">
            {scene === 'global' ? '场景：ARPANET 到全球互联网' : '场景：中国互联网接入'}
          </text>
          {frame.links.map((link) => {
            const from = nodeById.get(link.from)
            const to = nodeById.get(link.to)
            if (!from || !to || link.progress <= 0) return null
            const x = from.x + (to.x - from.x) * link.progress
            const y = from.y + (to.y - from.y) * link.progress
            return (
              <line
                key={`${link.from}-${link.to}`}
                x1={from.x}
                y1={from.y}
                x2={x}
                y2={y}
                stroke="#3b6ea5"
                strokeWidth="3"
              />
            )
          })}
          {frame.nodes.map((node) => {
            if (!node.visible) return null
            const early = highlightEarly && node.year <= (scene === 'global' ? 1969 : 1987)
            return (
              <g key={node.id} data-node={node.id}>
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={node.justAppeared ? 16 : 13}
                  fill={early ? '#c45c26' : '#1f6feb'}
                  stroke="#0f3d68"
                  strokeWidth="2"
                />
                <text x={node.x} y={node.y - 20} textAnchor="middle" fontSize="15" fill="#10233a">
                  {node.label}
                </text>
              </g>
            )
          })}
        </svg>
      }
    />
  )
}
