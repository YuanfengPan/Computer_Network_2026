import { useEffect, useState } from 'react'
import { Slider, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { HostsCanvas } from './HostsCanvas'
import { flowDuration, flowScene } from './flowScene'

const { Text } = Typography

export function FlowDemo({ onState }: { onState: (stateId: string) => void }) {
  const [readEveryMs, setReadEveryMs] = useState(800)
  const [pauseReads, setPauseReads] = useState(true)
  const player = useTimelinePlayer(flowDuration(), 200)
  const scene = flowScene({ readEveryMs, pauseReads }, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [readEveryMs, pauseReads])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  const windowLeft = 200
  const windowWidth = 320
  const usedWidth = (scene.bufferUsed / scene.bufferSize) * windowWidth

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
            leftState={`未确认受窗口限制`}
            rightState={`窗口 ${scene.rwnd}`}
            leftNote={scene.senderNote}
            rightNote={scene.receiverNote}
            packets={scene.packets}
            timerText={scene.timerText}
            timerRatio={scene.timerRatio}
            footer={`接收窗口 = 缓存 ${scene.bufferSize} − 已收未读 ${scene.bufferUsed} = ${scene.rwnd}`}
          />
          <svg viewBox="0 0 720 120" role="img" aria-label="接收窗口边界" style={{ width: 720, height: 'auto' }}>
            <text className="lecture-svg-label" x="24" y="28">
              接收缓存与窗口边界
            </text>
            <rect x={windowLeft} y="44" width={windowWidth} height="36" fill="#f5f5f5" stroke="#595959" />
            <rect x={windowLeft} y="44" width={usedWidth} height="36" fill="#ffd591" />
            <line x1={windowLeft} y1="40" x2={windowLeft} y2="88" stroke="#1677ff" strokeWidth="3" />
            <line
              x1={windowLeft + windowWidth}
              y1="40"
              x2={windowLeft + windowWidth}
              y2="88"
              stroke="#1677ff"
              strokeWidth="3"
            />
            <text className="lecture-svg-small" x={windowLeft} y="108">
              已读 {scene.lastRead}
            </text>
            <text className="lecture-svg-small" x={windowLeft + windowWidth - 70} y="108">
              窗口右界
            </text>
            <text className="lecture-svg-label" x="540" y="68">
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
