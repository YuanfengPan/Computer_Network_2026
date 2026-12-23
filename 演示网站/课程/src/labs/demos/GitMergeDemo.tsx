import { useEffect, useMemo, useState } from 'react'
import { Switch, Typography } from 'antd'
import { PlayerShell, useStepPlayer } from '../../shared/player'
import { eventsThrough, stepBlend } from '../stepPlayback'
import { GIT_INTERVAL_MS, GIT_NODES, buildGitSteps } from './gitModel'

const { Text } = Typography

function nodeById(id: string) {
  return GIT_NODES.find((node) => node.id === id)
}

export function GitMergeDemo() {
  const [conflict, setConflict] = useState(false)
  const steps = useMemo(() => buildGitSteps(conflict), [conflict])
  const player = useStepPlayer(steps.length, GIT_INTERVAL_MS)
  const { from, frac } = stepBlend(player.timeMs, GIT_INTERVAL_MS, steps.length - 1)
  const current = steps[from]
  const shown = current

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [conflict])

  const events = eventsThrough(
    steps.map((step) => ({ id: step.id, text: step.event })),
    from,
  )

  const mainNode = nodeById(shown.mainAt) ?? GIT_NODES[0]
  const goodbyeNode = shown.goodbyeAt ? nodeById(shown.goodbyeAt) : null
  const labelsShareCommit = Boolean(goodbyeNode && shown.goodbyeAt === shown.mainAt)
  const mainLabelX = labelsShareCommit ? mainNode.x - 34 : mainNode.x
  const goodbyeLabelX = goodbyeNode
    ? labelsShareCommit
      ? goodbyeNode.x + 42
      : goodbyeNode.x
    : 0
  const mergeFrom = nodeById('goodbye')
  const mergeTo = nodeById('merge')
  const mergeProgress = shown.merged ? 1 : shown.merging ? Math.max(frac, 0.2) : 0
  const mergeX =
    mergeFrom && mergeTo ? mergeFrom.x + (mergeTo.x - mergeFrom.x) * mergeProgress : 0
  const mergeY =
    mergeFrom && mergeTo ? mergeFrom.y + (mergeTo.y - mergeFrom.y) * mergeProgress : 0

  return (
    <PlayerShell
      title="Git 分支与合并"
      caption={current.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      events={events}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <label style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          <Switch checked={conflict} onChange={setConflict} />
          <Text>两边改同一行，制造合并冲突</Text>
        </label>
      }
      canvas={
        <svg viewBox="0 0 720 360" role="img" aria-label="Git 分支合并图">
          <rect x="0" y="0" width="720" height="360" fill="#fbfdff" />
          <text x="16" y="24" fontSize="15" fill="#0f3d68">
            示例仓库 git_learn/example · 当前在 {shown.head}
          </text>
          {shown.visible.includes('goodbye') ? (
            <line x1="78" y1="168" x2="248" y2="78" stroke="#7a8ea3" strokeWidth="3" />
          ) : null}
          {shown.visible.includes('bang') ? (
            <line x1="78" y1="168" x2="248" y2="248" stroke="#7a8ea3" strokeWidth="3" />
          ) : null}
          {shown.merged ? (
            <>
              <line x1="248" y1="78" x2="400" y2="168" stroke="#1f7a3a" strokeWidth="3" />
              <line x1="248" y1="248" x2="400" y2="168" stroke="#1f7a3a" strokeWidth="3" />
            </>
          ) : null}
          {shown.merging && mergeFrom && mergeTo ? (
            <circle cx={mergeX} cy={mergeY} r="8" fill={shown.conflict ? '#c0392b' : '#0f3d68'} />
          ) : null}
          {GIT_NODES.filter((node) => shown.visible.includes(node.id)).map((node) => (
            <g key={node.id}>
              <circle
                cx={node.x}
                cy={node.y}
                r="16"
                fill={node.id === 'merge' ? '#1f7a3a' : '#0f3d68'}
              />
              <text x={node.x} y={node.y + 34} fontSize="12" fill="#16324f" textAnchor="middle">
                {node.label}
              </text>
            </g>
          ))}
          <g>
            <rect x={mainLabelX - 28} y={mainNode.y - 40} width="56" height="20" rx="4" fill="#0f3d68" />
            <text x={mainLabelX} y={mainNode.y - 26} fontSize="12" fill="#fff" textAnchor="middle">
              main
            </text>
          </g>
          {goodbyeNode ? (
            <g>
              <rect
                x={goodbyeLabelX - 36}
                y={goodbyeNode.y - 40}
                width="72"
                height="20"
                rx="4"
                fill="#8a5a00"
              />
              <text
                x={goodbyeLabelX}
                y={goodbyeNode.y - 26}
                fontSize="12"
                fill="#fff"
                textAnchor="middle"
              >
                goodbye
              </text>
            </g>
          ) : null}
          <rect x="508" y="48" width="196" height="250" rx="8" fill="#fff" stroke="#c5d3e0" />
          <text x="520" y="70" fontSize="13" fill="#0f3d68">
            工作区 hello.cpp
          </text>
          {shown.fileLines.slice(0, 10).map((line, index) => (
            <text
              key={`${line}-${index}`}
              x="520"
              y={92 + index * 18}
              fontSize="12"
              fill={shown.conflict ? '#c0392b' : '#234'}
            >
              {line.length > 24 ? `${line.slice(0, 24)}…` : line || ' '}
            </text>
          ))}
          <text x="16" y="340" fontSize="12" fill="#4a6278">
            {shown.conflict
              ? '冲突：合并提交尚未出现，圆点停在合并途中。'
              : shown.merged
                ? '合并完成：main 已移到合并提交。'
                : '圆点沿分支移动。暂停后位置保持不变。'}
          </text>
        </svg>
      }
    />
  )
}
