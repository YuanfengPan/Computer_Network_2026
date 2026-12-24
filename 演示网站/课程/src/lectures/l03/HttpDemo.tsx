import { useEffect, useMemo, useState, type ReactNode } from 'react'
import { Radio, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { buildHttpScene, HTTP_HOST, httpDuration, type HttpMode } from './httpScene'
import { wrapSvgLabel } from './motion'
import { StepQuestionPanel } from './StepQuestionPanel'
import { httpStepAt } from './steps'

const { Text } = Typography

const MODE_OPTIONS = [
  { label: 'HTTP/1.0', value: 'v10' },
  { label: 'HTTP/1.1', value: 'v11' },
  { label: '流水线', value: 'pipe' },
  { label: 'HTTP/2', value: 'h2' },
  { label: 'Cookie', value: 'cookie' },
  { label: '代理缓存', value: 'proxy' },
]

function Host({ x, title, status }: { x: number; title: string; status: string }) {
  const lines = wrapSvgLabel(status, HTTP_HOST.halfW * 2 - 16, 12)
  return (
    <g>
      <rect
        x={x - HTTP_HOST.halfW}
        y={HTTP_HOST.top}
        width={HTTP_HOST.halfW * 2}
        height={HTTP_HOST.height}
        rx={8}
        fill="#fff"
        stroke="#0f3d68"
        strokeWidth={2}
      />
      <text x={x} y={46} textAnchor="middle" fontSize={16} fontWeight={700} fill="#0f3d68">
        {title}
      </text>
      {lines.slice(0, 3).map((line, index) => (
        <text key={`${line}-${index}`} x={x} y={68 + index * 14} textAnchor="middle" fontSize={12} fill="#333">
          {line}
        </text>
      ))}
    </g>
  )
}

function HttpPlayer({
  mode,
  revisit,
  cacheHit,
  modified,
  onState,
  params,
}: {
  mode: HttpMode
  revisit: boolean
  cacheHit: boolean
  modified: boolean
  onState: (stateId: string) => void
  params: ReactNode
}) {
  const options = useMemo(() => ({ revisit, cacheHit, modified }), [revisit, cacheHit, modified])
  const durationMs = httpDuration(mode, options)
  const player = useTimelinePlayer(durationMs, 200)
  const scene = buildHttpScene(mode, player.timeMs, options)
  const step = httpStepAt(mode, player.timeMs, options)
  const showProxy = mode === 'proxy'
  const [answerEpoch, setAnswerEpoch] = useState(0)

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="同一页面的多个对象：连接方式、Cookie 与代理缓存"
      caption={step.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={() => {
        player.reset()
        setAnswerEpoch((value) => value + 1)
      }}
      events={scene.events.map((event) => ({ id: event.id, text: event.text }))}
      params={params}
      slide={step.slide}
      stepId={step.id}
      stepQuestion={
        <StepQuestionPanel
          key={`${step.id}-${answerEpoch}`}
          step={step}
          currentStepId={step.id}
          demoState={scene.stateId}
        />
      }
      canvas={
        <svg
          viewBox="0 0 720 320"
          width={720}
          height={320}
          role="img"
          aria-label="HTTP 过程动画"
          data-scene-time={player.timeMs}
          data-scene-caption={scene.caption}
          data-client-status={scene.client}
          data-server-status={scene.server}
        >
          <rect x={0} y={0} width={720} height={320} fill="#f7fbff" />
          <line x1={92} y1={186} x2={showProxy ? 360 : 628} y2={186} stroke="#91caff" strokeWidth={4} />
          {showProxy ? <line x1={360} y1={186} x2={628} y2={186} stroke="#91caff" strokeWidth={4} /> : null}
          <Host x={92} title="浏览器" status={scene.client} />
          {showProxy ? <Host x={360} title="Web 代理" status={scene.middle} /> : null}
          <Host x={628} title="原始服务器" status={scene.server} />
          {scene.packets.map((packet) => (
            <g key={packet.id} transform={`translate(${packet.x}, ${packet.y})`} data-packet-id={packet.id} data-packet-x={packet.x}>
              <rect x={-78} y={-14} width={156} height={28} rx={6} fill={packet.fill} stroke="#333" />
              <text textAnchor="middle" y={5} fontSize={12} fill="#111">
                {packet.label}
              </text>
            </g>
          ))}
          <text x={16} y={308} fontSize={14} fill="#333">
            已交付：{scene.chips.length ? scene.chips.join('、') : '尚无对象'}
          </text>
        </svg>
      }
    />
  )
}

export function HttpDemo({ onState }: { onState: (stateId: string) => void }) {
  const [mode, setMode] = useState<HttpMode>('v10')
  const [revisit, setRevisit] = useState(false)
  const [cacheHit, setCacheHit] = useState(false)
  const [modified, setModified] = useState(false)

  const params = (
    <Space orientation="vertical" size="small" style={{ width: '100%' }}>
      <Radio.Group
        optionType="button"
        value={mode}
        onChange={(event) => setMode(event.target.value as HttpMode)}
        style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}
      >
        {MODE_OPTIONS.map((option) => (
          <Radio.Button key={option.value} value={option.value}>
            {option.label}
          </Radio.Button>
        ))}
      </Radio.Group>
      {mode === 'cookie' ? (
        <Space>
          <Text>再次访问</Text>
          <Switch checked={revisit} onChange={setRevisit} />
        </Space>
      ) : null}
      {mode === 'proxy' ? (
        <Space wrap>
          <Text>缓存命中</Text>
          <Switch checked={cacheHit} onChange={setCacheHit} />
          <Text>对象已修改</Text>
          <Switch checked={modified} onChange={setModified} disabled={!cacheHit} />
        </Space>
      ) : null}
    </Space>
  )

  return (
    <HttpPlayer
      key={`${mode}-${revisit}-${cacheHit}-${modified}`}
      mode={mode}
      revisit={revisit}
      cacheHit={cacheHit}
      modified={modified}
      onState={onState}
      params={params}
    />
  )
}
