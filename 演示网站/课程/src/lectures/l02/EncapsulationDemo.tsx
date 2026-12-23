import { useEffect, useMemo, useState } from 'react'
import { Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import { ENCAP_DURATION_MS, encapFrame } from './encapModel'

const { Text } = Typography

export function EncapsulationDemo({
  onStateChange,
}: {
  onStateChange?: (stateId: string, hint: string) => void
}) {
  const player = useTimelinePlayer(ENCAP_DURATION_MS, 200)
  const [withRouter, setWithRouter] = useState(true)
  const frame = useMemo(() => encapFrame(player.timeMs, withRouter), [player.timeMs, withRouter])

  useEffect(() => {
    onStateChange?.(frame.stateId, frame.caption)
  }, [frame.caption, frame.stateId, onStateChange])

  const events = useMemo(() => {
    const items = []
    if (player.timeMs >= 1000) items.push({ id: 'ht', text: '加上传输层首部 Ht' })
    if (player.timeMs >= 2200) items.push({ id: 'hn', text: '加上网络层首部 Hn' })
    if (player.timeMs >= 3400) items.push({ id: 'hl', text: '加上链路层首部 Hl' })
    if (player.timeMs >= 6200) items.push({ id: 'sw', text: '交换机按链路层转发' })
    if (withRouter && player.timeMs >= 8600) items.push({ id: 'rt', text: '路由器解到网络层后重新封装' })
    if (player.timeMs >= 11000) items.push({ id: 'rx', text: '主机 B 解封装并交付 hello' })
    return items
  }, [player.timeMs, withRouter])

  const chips = [...frame.headers, frame.payload]

  return (
    <PlayerShell
      title="逐层封装与解封装"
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
        <Space>
          <Switch checked={withRouter} onChange={setWithRouter} />
          <Text>路径经过路由器（关闭后只经过交换机）</Text>
        </Space>
      }
      canvas={
        <svg viewBox="0 0 720 340" role="img" aria-label="封装解封装动画" data-demo="encap">
          <rect x="0" y="0" width="720" height="340" fill="#fbf8ff" />
          <text x="16" y="28" fontSize="17" fill="#0f3d68" data-clock="encap">
            封装时钟 {(frame.timerMs / 1000).toFixed(2)} 秒
          </text>
          <text x="16" y="50" fontSize="14" fill="#24384d">
            当前单元：{chips.join(' ')}
          </text>

          {[
            { x: 40, label: '主机A', note: frame.hostA },
            { x: 210, label: '交换机', note: frame.switchLabel },
            { x: 390, label: '路由器', note: frame.routerLabel },
            { x: 570, label: '主机B', note: frame.hostB },
          ].map((node) => (
            <g key={node.label}>
              <rect x={node.x} y="80" width="120" height="70" rx="8" fill="#efe8fb" stroke="#4b3b78" />
              <text x={node.x + 60} y="106" textAnchor="middle" fontSize="16" fill="#2d2154">
                {node.label}
              </text>
              <text x={node.x + 60} y="130" textAnchor="middle" fontSize="12" fill="#10233a">
                {node.note.length > 12 ? `${node.note.slice(0, 12)}…` : node.note}
              </text>
            </g>
          ))}

          <g data-packet="encap">
            {chips.map((chip, index) => {
              const chipX = Math.min(frame.packetX, 700 - chips.length * 46) + index * 46
              return (
                <g key={`${chip}-${index}`}>
                  <rect x={chipX} y={frame.packetY} width="44" height="28" rx="4" fill={chip === 'hello' ? '#1f6feb' : '#c45c26'} />
                  <text x={chipX + 22} y={frame.packetY + 19} textAnchor="middle" fontSize="13" fill="#fff">
                    {chip}
                  </text>
                </g>
              )
            })}
          </g>
          <text x="16" y="250" fontSize="15" fill="#10233a">
            主机A：{frame.hostA}
          </text>
          <text x="16" y="274" fontSize="15" fill="#10233a">
            交换机：{frame.switchLabel}
          </text>
          <text x="16" y="298" fontSize="15" fill="#10233a">
            路由器：{frame.routerLabel}
          </text>
          <text x="16" y="322" fontSize="15" fill="#10233a">
            主机B：{frame.hostB}
          </text>
        </svg>
      }
    />
  )
}
