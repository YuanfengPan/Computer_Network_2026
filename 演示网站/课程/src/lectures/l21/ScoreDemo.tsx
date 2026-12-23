import { useEffect } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { scoreDuration, scoreView, type AnswerFocus, type ScoreScene } from './scoreModel'

const { Text } = Typography

export function ScoreDemo({
  scene,
  focus,
  onScene,
  onFocus,
  onState,
}: {
  scene: ScoreScene
  focus: AnswerFocus
  onScene: (scene: ScoreScene) => void
  onFocus: (focus: AnswerFocus) => void
  onState: (stateId: string) => void
}) {
  const player = useTimelinePlayer(scoreDuration(), 400)
  const view = scoreView(player.timeMs, scene, focus)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, focus])

  return (
    <PlayerShell
      title="同一知识点：缺步骤和完整推理怎样给分"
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
          viewBox="0 0 960 600"
          width={960}
          height={600}
          role="img"
          aria-label="答题给分对照动画"
          data-demo-state={view.stateId}
          data-time-ms={Math.round(player.timeMs)}
        >
          <rect x="0" y="0" width="960" height="600" fill="#f7fbff" />
          <text x="24" y="32" fontSize="16" fontWeight="700" fill="#0f3d68">
            {view.clockLabel}
          </text>
          <text x="280" y="32" fontSize="15" fill="#1f1f1f">
            满分 {view.maxScore}
          </text>

          <rect
            x="24"
            y="56"
            width="430"
            height="300"
            rx="10"
            fill={focus === 'incomplete' ? '#fff7e6' : '#fff'}
            stroke="#0f3d68"
            strokeWidth="2"
          />
          <text x="40" y="84" fontSize="16" fontWeight="700" fill="#0f3d68">
            缺步骤答卷
          </text>
          <text x="40" y="112" fontSize="18" fontWeight="700" fill="#1f1f1f">
            得分 {view.incompleteScore} / {view.maxScore}
          </text>
          {view.incompleteLines.map((line, index) => (
            <text key={`bad-${line}`} x="40" y={148 + index * 28} fontSize="15" fill="#1f1f1f">
              {line}
            </text>
          ))}

          <rect
            x="506"
            y="56"
            width="430"
            height="300"
            rx="10"
            fill={focus === 'complete' ? '#f6ffed' : '#fff'}
            stroke="#0f3d68"
            strokeWidth="2"
          />
          <text x="522" y="84" fontSize="16" fontWeight="700" fill="#0f3d68">
            完整推理答卷
          </text>
          <text x="522" y="112" fontSize="18" fontWeight="700" fill="#1f1f1f">
            得分 {view.completeScore} / {view.maxScore}
          </text>
          {view.completeLines.map((line, index) => (
            <text key={`good-${line}`} x="522" y={148 + index * 28} fontSize="15" fill="#1f1f1f">
              {line}
            </text>
          ))}

          {view.chips.map((chip) => (
            <g key={chip.id} data-chip-x={chip.x.toFixed(2)}>
              <rect x={chip.x - 70} y={chip.y + 368} width="140" height="26" rx="6" fill="#e6f4ff" stroke="#0f3d68" />
              <text x={chip.x} y={chip.y + 386} textAnchor="middle" fontSize="13" fontWeight="700" fill="#0f3d68">
                {chip.label}
              </text>
            </g>
          ))}

          <text x="24" y="512" fontSize="14" fill="#1f1f1f">
            得分牌从中间飞向当前评阅的答卷。暂停后得分牌和时钟停住。
          </text>
          <text x="24" y="538" fontSize="13" fill="#434343">
            当前评阅：{focus === 'complete' ? '完整推理' : '缺步骤'}。切换评阅对象会改变这一侧的最终得分。
          </text>
          <text x="24" y="564" fontSize="13" fill="#434343">
            得分牌停在答卷下方的空位里，不覆盖画布说明。
          </text>
        </svg>
      }
      params={
        <div className="l21-controls">
          <Text>题型</Text>
          <Segmented
            value={scene}
            options={[
              { label: '名词解释', value: 'term' },
              { label: '步骤问答', value: 'steps' },
              { label: '证明题', value: 'proof' },
            ]}
            onChange={(value) => onScene(value as ScoreScene)}
          />
          <Text>当前评阅</Text>
          <Segmented
            value={focus}
            options={[
              { label: '缺步骤', value: 'incomplete' },
              { label: '完整推理', value: 'complete' },
            ]}
            onChange={(value) => onFocus(value as AnswerFocus)}
          />
        </div>
      }
    />
  )
}
