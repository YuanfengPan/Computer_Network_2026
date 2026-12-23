import { useEffect, useState } from 'react'
import { Slider, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { HostsCanvas } from './HostsCanvas'
import { flowDuration, flowScene } from './flowScene'

const { Text } = Typography

export function FlowDemo({ onState }: { onState: (stateId: string) => void }) {
  const [readEveryMs, setReadEveryMs] = useState(800)
  const [pauseReads, setPauseReads] = useState(true)
  const params = { readEveryMs, pauseReads }
  const durationMs = flowDuration(params)
  const player = useTimelinePlayer(durationMs, 200)
  const scene = flowScene(params, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [readEveryMs, pauseReads])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  const axisLeft = 48
  const cell = 36
  const xOf = (byte: number) => axisLeft + byte * cell
  const leftX = xOf(scene.lastRead)
  const rightX = xOf(scene.lastRead + scene.bufferSize)
  const usedX = xOf(scene.lastRcvd)
  const tickCount = Math.max(8, scene.lastRead + scene.bufferSize + 2)
  const ticks = Array.from({ length: tickCount }, (_, index) => index)

  return (
    <PlayerShell
      title="流量控制：接收窗口与零窗口探测"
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
            leftState="未确认受窗口限制"
            rightState={`窗口 ${scene.rwnd}`}
            leftNote={scene.senderNote}
            rightNote={scene.receiverNote}
            packets={scene.packets}
            timerText={scene.timerText}
            timerRatio={scene.timerRatio}
            footer={`接收窗口 = 缓存 ${scene.bufferSize} − 已收未读 ${scene.bufferUsed} = ${scene.rwnd}`}
          />
          <svg viewBox="0 0 720 150" role="img" aria-label="接收窗口边界" style={{ width: 720, height: 'auto' }}>
            <text className="lecture-svg-label" x="24" y="24">
              接收窗口随已读边界前移
            </text>
            {ticks.map((tick) => (
              <g key={tick}>
                <line x1={xOf(tick)} y1="48" x2={xOf(tick)} y2="96" stroke="#d9d9d9" />
                <text className="lecture-svg-small" x={xOf(tick)} y="118" textAnchor="middle">
                  {tick}
                </text>
              </g>
            ))}
            <rect x={leftX} y="52" width={Math.max(0, rightX - leftX)} height="36" fill="#f5f5f5" stroke="#595959" />
            <rect x={leftX} y="52" width={Math.max(0, usedX - leftX)} height="36" fill="#ffd591" />
            <line x1={leftX} y1="44" x2={leftX} y2="96" stroke="#1677ff" strokeWidth="3" />
            <line x1={rightX} y1="44" x2={rightX} y2="96" stroke="#1677ff" strokeWidth="3" />
            <text className="lecture-svg-small" x={leftX} y="140" textAnchor="middle">
              已读 {scene.lastRead}
            </text>
            <text className="lecture-svg-small" x={rightX} y="140" textAnchor="middle">
              右界 {scene.lastRead + scene.bufferSize}
            </text>
            <text className="lecture-svg-label" x="520" y="72">
              窗口 {scene.rwnd}
            </text>
          </svg>
        </div>
      }
      params={
        <Space orientation="vertical" style={{ width: '100%' }}>
          <Text>应用读取间隔 {readEveryMs} ms</Text>
          <Slider min={400} max={1600} step={200} value={readEveryMs} onChange={setReadEveryMs} />
          <Space>
            <Switch checked={pauseReads} onChange={setPauseReads} />
            <Text onClick={() => setPauseReads((value) => !value)}>中途暂停应用读取，制造零窗口</Text>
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
