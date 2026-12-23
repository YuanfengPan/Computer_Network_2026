import { useEffect, useMemo, useState } from 'react'
import { InputNumber, Segmented, Slider, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import {
  DEFAULT_SWITCH_PARAMS,
  SWITCH_DURATION_MS,
  nodePositions,
  switchingFrame,
  type SwitchMode,
  type SwitchParams,
} from './delayModel'

const { Text } = Typography

export function SwitchingDemo({
  onStateChange,
}: {
  onStateChange?: (stateId: string, hint: string) => void
}) {
  const player = useTimelinePlayer(SWITCH_DURATION_MS, 200)
  const [params, setParams] = useState<SwitchParams>(DEFAULT_SWITCH_PARAMS)
  const frame = useMemo(() => switchingFrame(player.timeMs, params), [params, player.timeMs])
  const xs = nodePositions(params.hops)

  useEffect(() => {
    onStateChange?.(frame.stateId, `${frame.caption} 仿真时钟 ${frame.simMs.toFixed(3)} ms`)
  }, [frame.caption, frame.simMs, frame.stateId, onStateChange])

  const events = useMemo(() => {
    const items = [{ id: 'clock', text: `仿真时钟 ${frame.simMs.toFixed(3)} / ${frame.totalSimMs.toFixed(3)} ms` }]
    if (frame.queueLength > 0) items.push({ id: 'queue', text: `队列长度 ${frame.queueLength}` })
    if (frame.droppedCount > 0) items.push({ id: 'drop', text: `已丢弃 ${frame.droppedCount} 个分组` })
    if (params.mode !== 'packet') {
      items.push({ id: 'circuit', text: frame.circuitReady ? '电路交换已完成连接建立' : '电路交换正在建立连接' })
    }
    return items
  }, [frame, params.mode])

  const showPacket = params.mode !== 'circuit'
  const showCircuit = params.mode !== 'packet'

  return (
    <PlayerShell
      title="分组交换与电路交换"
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
        <Space orientation="vertical" style={{ width: '100%' }} size="small">
          <Segmented
            value={params.mode}
            onChange={(value) => setParams((prev) => ({ ...prev, mode: value as SwitchMode }))}
            options={[
              { label: '分组交换', value: 'packet' },
              { label: '电路交换', value: 'circuit' },
              { label: '并排对比', value: 'both' },
            ]}
          />
          <label>
            <Text>链路速率 {params.rateMbps} Mbps</Text>
            <Slider
              min={1}
              max={100}
              value={params.rateMbps}
              onChange={(value) => setParams((prev) => ({ ...prev, rateMbps: value }))}
            />
          </label>
          <Space wrap>
            <label>
              <Text>跳数 </Text>
              <InputNumber
                min={1}
                max={4}
                value={params.hops}
                onChange={(value) => setParams((prev) => ({ ...prev, hops: Number(value) || 1 }))}
              />
            </label>
            <label>
              <Text>分组长度 L（bit） </Text>
              <InputNumber
                min={1000}
                max={20000}
                step={1000}
                value={params.lengthBits}
                onChange={(value) => setParams((prev) => ({ ...prev, lengthBits: Number(value) || 10000 }))}
              />
            </label>
            <label>
              <Text>每跳传播时延（ms） </Text>
              <InputNumber
                min={0.2}
                max={5}
                step={0.2}
                value={params.propMs}
                onChange={(value) => setParams((prev) => ({ ...prev, propMs: Number(value) || 1 }))}
              />
            </label>
          </Space>
          <Space>
            <Switch
              checked={params.congested}
              onChange={(checked) => setParams((prev) => ({ ...prev, congested: checked, mode: 'packet' }))}
            />
            <Text>到达速率超过链路速率（排队并可能丢包）</Text>
          </Space>
        </Space>
      }
      canvas={
        <svg viewBox="0 0 720 500" role="img" aria-label="分组交换与电路交换对比" data-demo="switching">
          <rect x="0" y="0" width="720" height="500" fill="#f8fbff" />
          <text x="16" y="24" fontSize="16" fill="#0f3d68" data-clock="sim">
            仿真时钟 {frame.simMs.toFixed(3)} / {frame.totalSimMs.toFixed(3)} ms
          </text>
          <text x="16" y="44" fontSize="14" fill="#24384d">
            L/R {frame.transMs.toFixed(3)} ms · 传播 {frame.propMs.toFixed(2)} ms
          </text>
          <text x="16" y="62" fontSize="14" fill="#24384d">
            处理 {frame.procMs.toFixed(2)} ms · 排队 {frame.queueMs.toFixed(3)} ms
          </text>

          {showPacket ? (
            <g>
              <text x="16" y="86" fontSize="15" fill="#0f3d68">
                分组交换：存储转发
              </text>
              {xs.map((x, index) => (
                <g key={`p-node-${index}`}>
                  <rect x={x - 28} y="118" width="56" height="36" rx="6" fill="#e8f1fa" stroke="#0f3d68" />
                  <text x={x} y="141" textAnchor="middle" fontSize="13" fill="#10233a">
                    {frame.nodeLabels[index]}
                  </text>
                </g>
              ))}
              {xs.slice(0, -1).map((x, index) => (
                <line key={`p-link-${index}`} x1={x + 28} y1="136" x2={xs[index + 1] - 28} y2="136" stroke="#7a93ad" strokeWidth="3" />
              ))}
              {frame.packetViews.map((packet) =>
                packet.visible ? (
                  <g key={packet.id} data-packet={packet.id}>
                    <rect
                      x={packet.x}
                      y={packet.y}
                      width={packet.dropped ? 78 : 36}
                      height="24"
                      rx="4"
                      fill={packet.dropped ? '#a32020' : packet.stored ? '#c45c26' : '#1f6feb'}
                    />
                    <text x={packet.x + (packet.dropped ? 39 : 18)} y={packet.y + 17} textAnchor="middle" fontSize="13" fill="#fff">
                      {packet.label}
                    </text>
                  </g>
                ) : null,
              )}
              {params.congested ? (
                <text x="16" y="172" fontSize="14" fill="#10233a" data-queue-text="switching">
                  队列长度 {frame.queueLength} · 丢弃 {frame.droppedCount}
                </text>
              ) : null}
            </g>
          ) : null}

          {showCircuit ? (
            <g>
              <text x="16" y={showPacket ? 268 : 78} fontSize="15" fill="#0f3d68">
                电路交换：先预留，再连续传送
              </text>
              {xs.map((x, index) => (
                <g key={`c-node-${index}`}>
                  <rect
                    x={x - 28}
                    y={showPacket ? 300 : 118}
                    width="56"
                    height="36"
                    rx="6"
                    fill={frame.circuitReady ? '#e7f6ea' : '#fff4e8'}
                    stroke="#0f3d68"
                  />
                  <text x={x} y={showPacket ? 323 : 141} textAnchor="middle" fontSize="13" fill="#10233a">
                    {frame.nodeLabels[index]}
                  </text>
                </g>
              ))}
              {xs.slice(0, -1).map((x, index) => (
                <line
                  key={`c-link-${index}`}
                  x1={x + 28}
                  y1={showPacket ? 318 : 136}
                  x2={xs[index + 1] - 28}
                  y2={showPacket ? 318 : 136}
                  stroke={frame.circuitReady ? '#2f6b3a' : '#c45c26'}
                  strokeWidth="3"
                />
              ))}
              {frame.circuitBits.map((bit) => (
                <g key={bit.id} data-bit={bit.id}>
                  <circle cx={bit.x} cy={bit.y} r="8" fill="#2f6b3a" />
                  {bit.label ? (
                    <text x={bit.x} y={bit.y + 24} textAnchor="middle" fontSize="12" fill="#10233a">
                      {bit.label}
                    </text>
                  ) : null}
                </g>
              ))}
            </g>
          ) : null}
        </svg>
      }
    />
  )
}
