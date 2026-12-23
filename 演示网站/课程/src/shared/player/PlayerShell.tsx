import { Button, List, Typography } from 'antd'
import { PauseCircleOutlined, PlayCircleOutlined, ReloadOutlined, StepForwardOutlined } from '@ant-design/icons'
import type { PlayerShellProps } from './types'

const { Paragraph, Title, Text } = Typography

function formatSeconds(timeMs: number): string {
  return `${(timeMs / 1000).toFixed(1)} 秒`
}

export function PlayerShell({
  title,
  caption,
  playing,
  canStep = true,
  timeMs,
  durationMs,
  canvas,
  params,
  events,
  onPlay,
  onPause,
  onStep,
  onReset,
}: PlayerShellProps) {
  const showClock = timeMs !== undefined && durationMs !== undefined

  return (
    <section className="player-shell" aria-label={title}>
      <Title level={4} style={{ marginTop: 0 }}>
        {title}
      </Title>
      <div className="player-canvas">
        <div className="player-canvas-stage">{canvas}</div>
      </div>
      <Paragraph className="player-caption">{caption}</Paragraph>
      {showClock ? (
        <Paragraph className="player-clock">
          当前时刻 {formatSeconds(timeMs)} / {formatSeconds(durationMs)}
          {playing ? ' · 播放中' : ' · 已暂停，画面停在这一刻'}
        </Paragraph>
      ) : null}
      <div className="player-controls">
        {playing ? (
          <Button icon={<PauseCircleOutlined />} onClick={onPause}>
            暂停
          </Button>
        ) : (
          <Button type="primary" icon={<PlayCircleOutlined />} onClick={onPlay} disabled={!canStep}>
            播放
          </Button>
        )}
        <Button icon={<StepForwardOutlined />} onClick={onStep} disabled={!canStep}>
          单步
        </Button>
        <Button icon={<ReloadOutlined />} onClick={onReset}>
          重置
        </Button>
      </div>
      {params ? (
        <div className="player-params">
          <Text strong>参数</Text>
          <div className="player-params-body">{params}</div>
        </div>
      ) : null}
      <div className="player-events">
        <Text strong>事件记录</Text>
        <List
          size="small"
          className="player-event-list"
          locale={{ emptyText: '尚未开始' }}
          dataSource={events}
          renderItem={(item, index) => (
            <List.Item>
              {index + 1}. {item.text}
            </List.Item>
          )}
        />
      </div>
    </section>
  )
}
