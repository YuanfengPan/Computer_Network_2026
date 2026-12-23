import { useEffect, useMemo, useState } from 'react'
import { Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared/player'
import { CREDENTIAL_DURATION_MS, credentialFrame } from './credentialModel'

const { Text } = Typography

export function CredentialChainDemo({
  onStateChange,
}: {
  onStateChange?: (stateId: string, hint: string) => void
}) {
  const player = useTimelinePlayer(CREDENTIAL_DURATION_MS, 250)
  const [samePassword, setSamePassword] = useState(true)
  const frame = useMemo(
    () => credentialFrame(player.timeMs, samePassword),
    [player.timeMs, samePassword],
  )

  useEffect(() => {
    onStateChange?.(frame.stateId, `${frame.phaseLabel} · ${frame.caption}`)
  }, [frame.caption, frame.phaseLabel, frame.stateId, onStateChange])

  const events = useMemo(() => {
    const items = []
    if (player.timeMs >= 800) items.push({ id: 'dump', text: '拖库开始：用户资料离开网站 A' })
    if (player.timeMs >= 4500) items.push({ id: 'wash', text: '洗库开始：数据进入黑产市场' })
    if (player.timeMs >= 8000) items.push({ id: 'stuff', text: '撞库开始：用泄露凭证尝试网站 B' })
    if (player.timeMs >= 11500) {
      items.push({
        id: 'result',
        text: samePassword ? '撞库成功：两站密码相同' : '撞库失败：网站 B 密码不同',
      })
    }
    return items
  }, [player.timeMs, samePassword])

  const timerRatio = frame.timerTotalMs === 0 ? 0 : frame.timerMs / frame.timerTotalMs

  return (
    <PlayerShell
      title="拖库、洗库、撞库"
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
        <Space>
          <Switch checked={samePassword} onChange={setSamePassword} />
          <Text>网站 B 与网站 A 使用相同密码</Text>
        </Space>
      }
      canvas={
        <svg viewBox="0 0 720 380" role="img" aria-label="拖库洗库撞库动画" data-demo="credential-chain">
          <rect x="0" y="0" width="720" height="380" fill="#fffaf5" />
          <text x="16" y="26" fontSize="17" fill="#0f3d68">
            当前步骤：{frame.phaseLabel}
          </text>
          <text x="16" y="48" fontSize="15" fill="#35506b" data-clock="cred-timer">
            本步计时 {(frame.timerMs / 1000).toFixed(2)} / {(frame.timerTotalMs / 1000).toFixed(2)} 秒
          </text>
          <rect x="16" y="64" width="280" height="12" fill="#f0e6d8" />
          <rect x="16" y="64" width={280 * timerRatio} height="12" fill="#c45c26" data-timer-bar="cred" />

          <rect x="40" y="110" width="150" height="150" rx="8" fill="#e8f1fa" stroke="#0f3d68" />
          <text x="115" y="136" textAnchor="middle" fontSize="16" fill="#0f3d68">
            网站 A
          </text>
          <text x="115" y="168" textAnchor="middle" fontSize="14" fill="#10233a">
            {frame.siteA}
          </text>

          <rect x="285" y="100" width="150" height="90" rx="8" fill="#fff1e6" stroke="#c45c26" />
          <text x="360" y="128" textAnchor="middle" fontSize="16" fill="#8a3b12">
            攻击者
          </text>
          <text x="360" y="156" textAnchor="middle" fontSize="14" fill="#10233a">
            持有泄露记录
          </text>

          <rect x="500" y="90" width="180" height="100" rx="8" fill="#f6efe4" stroke="#8a3b12" />
          <text x="590" y="118" textAnchor="middle" fontSize="16" fill="#8a3b12">
            黑产市场
          </text>
          <text x="590" y="148" textAnchor="middle" fontSize="14" fill="#10233a">
            {frame.market}
          </text>

          <rect x="500" y="230" width="180" height="110" rx="8" fill="#eef7ee" stroke="#2f6b3a" />
          <text x="590" y="258" textAnchor="middle" fontSize="16" fill="#2f6b3a">
            网站 B
          </text>
          <text x="590" y="288" textAnchor="middle" fontSize="14" fill="#10233a">
            {frame.siteB}
          </text>

          {frame.records.map((record) =>
            record.visible ? (
              <g key={record.id} data-record={record.id}>
                <rect x={record.x} y={record.y} width="72" height="24" rx="4" fill="#1f6feb" />
                <text x={record.x + 36} y={record.y + 17} textAnchor="middle" fontSize="13" fill="#fff">
                  {record.label}
                </text>
              </g>
            ) : null,
          )}
        </svg>
      }
    />
  )
}
