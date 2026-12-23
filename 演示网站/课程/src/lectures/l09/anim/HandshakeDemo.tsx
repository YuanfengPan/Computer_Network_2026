import { useEffect, useState } from 'react'
import { Radio, Space, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../../shared'
import { HostsCanvas } from './HostsCanvas'
import { handshakeDuration, handshakeScene, type HandshakeScenario } from './handshakeScene'

const { Text } = Typography

const OPTIONS: { label: string; value: HandshakeScenario }[] = [
  { label: '三次握手', value: 'three' },
  { label: '丢失 ACK', value: 'lost-ack' },
  { label: '两次握手失败', value: 'two-fail' },
  { label: '注入旧 SYN', value: 'old-syn' },
  { label: '四次挥手', value: 'close' },
  { label: 'FIN 丢失', value: 'fin-loss' },
]

export function HandshakeDemo({ onState }: { onState: (stateId: string) => void }) {
  const [scenario, setScenario] = useState<HandshakeScenario>('three')
  const durationMs = handshakeDuration(scenario)
  const player = useTimelinePlayer(durationMs, 200)
  const scene = handshakeScene(scenario, player.timeMs)

  useEffect(() => {
    player.reset()
  }, [scenario])

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="连接管理：握手与挥手"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      canvas={
        <HostsCanvas
          leftTitle="客户"
          rightTitle="服务器"
          leftState={scene.clientState}
          rightState={scene.serverState}
          leftNote={scene.clientNote}
          rightNote={scene.serverNote}
          packets={scene.packets}
          timerText={scene.timerText}
          timerRatio={scene.timerRatio}
          footer={`场景：${OPTIONS.find((item) => item.value === scenario)?.label ?? ''}`}
        />
      }
      params={
        <Space orientation="vertical" size="small">
          <Text>切换场景会改变后续报文和状态。旧 SYN 与丢失 ACK 都可以直接看到失败或恢复。</Text>
          <Radio.Group
            className="lecture-choice-wrap"
            value={scenario}
            onChange={(event) => setScenario(event.target.value as HandshakeScenario)}
          >
            {OPTIONS.map((item) => (
              <Radio.Button key={item.value} value={item.value}>
                {item.label}
              </Radio.Button>
            ))}
          </Radio.Group>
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
