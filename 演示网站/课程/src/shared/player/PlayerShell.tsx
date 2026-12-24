import { useState } from 'react'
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
  slide,
  stepId,
  stepQuestion,
}: PlayerShellProps) {
  const showClock = timeMs !== undefined && durationMs !== undefined
  const synced = Boolean(slide)
  const [zoomed, setZoomed] = useState(false)

  const canvasBlock = (
    <div className="player-canvas">
      <div className="player-canvas-stage">{canvas}</div>
    </div>
  )

  const captionBlock = (
    <Paragraph className="player-caption" data-player-caption="">
      {caption}
    </Paragraph>
  )

  const clockBlock = showClock ? (
    <Paragraph className="player-clock" data-player-time={timeMs}>
      当前时刻 {formatSeconds(timeMs)} / {formatSeconds(durationMs)}
      {playing ? ' · 播放中' : ' · 已暂停，画面停在这一刻'}
    </Paragraph>
  ) : null

  const controls = (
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
  )

  const paramsBlock = params ? (
    <div className="player-params">
      <Text strong>参数</Text>
      <div className="player-params-body">{params}</div>
    </div>
  ) : null

  const eventsBlock = (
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
  )

  return (
    <section
      className={synced ? 'player-shell player-shell-synced' : 'player-shell'}
      aria-label={title}
      data-player-step={stepId}
    >
      <Title level={4} style={{ marginTop: 0 }}>
        {title}
      </Title>
      {synced ? paramsBlock : null}
      {synced && slide ? (
        <div className="player-stage">
          <figure className="player-slide">
            <button
              type="button"
              className="player-slide-button"
              onClick={() => setZoomed(true)}
              aria-label={`放大查看第 ${slide.page} 页`}
            >
              <img src={slide.src} alt={slide.alt} data-slide-page={slide.page} />
            </button>
            <figcaption>第 {slide.page} 页 · 点按可放大</figcaption>
          </figure>
          {canvasBlock}
        </div>
      ) : (
        canvasBlock
      )}
      {captionBlock}
      {clockBlock}
      {controls}
      {synced && stepQuestion ? (
        <div className="player-step-question" data-step-question={stepId}>
          {stepQuestion}
        </div>
      ) : null}
      {synced ? null : paramsBlock}
      {eventsBlock}
      {zoomed && slide ? (
        <div
          className="player-slide-zoom"
          role="dialog"
          aria-modal="true"
          aria-label={`第 ${slide.page} 页幻灯片`}
          onClick={() => setZoomed(false)}
        >
          <img src={slide.src} alt={slide.alt} />
        </div>
      ) : null}
    </section>
  )
}
