import { useEffect } from 'react'
import { InputNumber, Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { seqDuration, seqView, type SeqProtocol } from './seqModel'

const { Text } = Typography

export function SeqDemo({
  protocol,
  windowSize,
  seqCount,
  onProtocol,
  onWindowSize,
  onSeqCount,
  onState,
}: {
  protocol: SeqProtocol
  windowSize: number
  seqCount: number
  onProtocol: (protocol: SeqProtocol) => void
  onWindowSize: (value: number) => void
  onSeqCount: (value: number) => void
  onState: (stateId: string) => void
}) {
  const player = useTimelinePlayer(seqDuration(), 400)
  const view = seqView(player.timeMs, protocol, windowSize, seqCount)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [protocol, windowSize, seqCount])

  const cell = 52
  const axisX = 80

  return (
    <PlayerShell
      title="GBN / SR 序号空间：可改窗口和序号范围"
      caption={view.caption}
      playing={player.playing}
      canStep
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      events={view.events}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      canvas={
        <svg
          viewBox="0 0 960 560"
          width={960}
          height={560}
          role="img"
          aria-label="序号空间反例动画"
          data-demo-state={view.stateId}
          data-time-ms={Math.round(player.timeMs)}
        >
          <rect x="0" y="0" width="960" height="560" fill="#f7fbff" />
          <text x="24" y="30" fontSize="16" fontWeight="700" fill="#0f3d68">
            {view.clockLabel}
          </text>
          <text x="250" y="30" fontSize="15" fill="#1f1f1f">
            {view.timerLabel}
          </text>
          <rect x="520" y="14" width="200" height="16" rx="4" fill="#f0f0f0" stroke="#0f3d68" />
          <rect x="520" y="14" width={200 * view.timerRatio} height="16" rx="4" fill="#91caff" />
          <text x="730" y="28" fontSize="13" fill="#1f1f1f">
            计时条随等待变长
          </text>

          <text x="24" y="58" fontSize="15" fontWeight="700" fill="#0f3d68">
            发送窗口
          </text>
          {Array.from({ length: view.seqCount }, (_, seq) => {
            const inside = view.sendWindow.includes(seq)
            return (
              <g key={`s-${seq}`}>
                <rect
                  x={axisX + seq * cell}
                  y="70"
                  width="44"
                  height="36"
                  fill={inside ? '#fff7e6' : '#fff'}
                  stroke={inside ? '#d46b08' : '#bfbfbf'}
                  strokeWidth={inside ? 3 : 1}
                />
                <text x={axisX + seq * cell + 22} y="94" textAnchor="middle" fontSize="15" fill="#1f1f1f">
                  {seq}
                </text>
              </g>
            )
          })}
          <text x="24" y="128" fontSize="14" fill="#1f1f1f">
            窗口 [{view.sendWindow.join(', ')}]。{view.senderNote}
          </text>

          <text x="24" y="360" fontSize="15" fontWeight="700" fill="#0f3d68">
            接收窗口
          </text>
          {Array.from({ length: view.seqCount }, (_, seq) => {
            const inside = view.recvWindow.includes(seq)
            return (
              <g key={`r-${seq}`}>
                <rect
                  x={axisX + seq * cell}
                  y="372"
                  width="44"
                  height="36"
                  fill={inside ? '#f6ffed' : '#fff'}
                  stroke={inside ? '#389e0d' : '#bfbfbf'}
                  strokeWidth={inside ? 3 : 1}
                />
                <text x={axisX + seq * cell + 22} y="396" textAnchor="middle" fontSize="15" fill="#1f1f1f">
                  {seq}
                </text>
              </g>
            )
          })}
          <text x="24" y="430" fontSize="14" fill="#1f1f1f">
            窗口 [{view.recvWindow.join(', ')}]。{view.receiverNote}
          </text>
          <text x="24" y="456" fontSize="15" fontWeight="700" fill="#0f3d68">
            {view.verdict}
          </text>

          <rect x="130" y="148" width="620" height="200" rx="8" fill="#eef5fb" stroke="#91a8bf" />
          <text x="146" y="168" fontSize="14" fill="#0f3d68">
            信道
          </text>
          {view.packets.map((packet) => (
            <g key={packet.id} data-packet-id={packet.id} data-packet-x={packet.x.toFixed(2)}>
              <rect
                x={packet.x - 46}
                y={packet.y - 14}
                width="92"
                height="26"
                rx="5"
                fill={packet.lost ? '#fff1f0' : '#fff7e6'}
                stroke={packet.lost ? '#cf1322' : '#0f3d68'}
              />
              <text x={packet.x} y={packet.y + 4} textAnchor="middle" fontSize="13" fontWeight="700" fill="#1f1f1f">
                {packet.label}
              </text>
            </g>
          ))}

          <text x="24" y="492" fontSize="14" fill="#1f1f1f">
            窗口用左右边界标出，不只靠改颜色。超时等待期间，丢失的确认仍留在信道上。
          </text>
          <text x="24" y="518" fontSize="13" fill="#434343">
            课件默认例子：窗口均为 3，序号 0、1、2、3。改窗口或序号个数后，可行结论会跟着变。
          </text>
          <text x="24" y="542" fontSize="13" fill="#434343">
            窄屏请左右滑动。序号、窗口边界、计时器和分组编号保持可读。
          </text>
        </svg>
      }
      params={
        <div className="l21-controls">
          <Text>协议</Text>
          <Segmented
            value={protocol}
            options={[
              { label: 'GBN', value: 'gbn' },
              { label: 'SR', value: 'sr' },
            ]}
            onChange={(value) => onProtocol(value as SeqProtocol)}
          />
          <Text>窗口</Text>
          <InputNumber min={1} max={5} value={windowSize} onChange={(value) => onWindowSize(typeof value === 'number' ? value : 3)} />
          <Text>序号个数</Text>
          <InputNumber min={2} max={8} value={seqCount} onChange={(value) => onSeqCount(typeof value === 'number' ? value : 4)} />
        </div>
      }
    />
  )
}
