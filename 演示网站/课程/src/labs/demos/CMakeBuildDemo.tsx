import { useEffect, useMemo, useState } from 'react'
import { Segmented, Switch, Typography } from 'antd'
import { PlayerShell, useStepPlayer } from '../../shared/player'
import { eventsThrough, stepBlend } from '../stepPlayback'
import {
  CMAKE_INTERVAL_MS,
  CMAKE_PROJECTS,
  buildCmakeSteps,
  type CmakeGenerator,
  type CmakeProjectId,
} from './cmakeModel'

const { Text } = Typography

const STAGES = [
  { x: 12, label: '源码目录' },
  { x: 128, label: '读取配置' },
  { x: 244, label: '构建目录' },
  { x: 360, label: '编译' },
  { x: 476, label: '链接 hello' },
  { x: 592, label: '运行' },
]
const BOX_W = 104

function boxFill(active: boolean, failed: boolean, done: boolean): string {
  if (failed && active) return '#fdecea'
  if (active) return '#d6e8f8'
  if (done) return '#e8f6ea'
  return '#f4f6f8'
}

export function CMakeBuildDemo() {
  const [projectId, setProjectId] = useState<CmakeProjectId>('hello3')
  const [generator, setGenerator] = useState<CmakeGenerator>('Ninja')
  const [outOfSource, setOutOfSource] = useState(true)
  const [missingHeaderPath, setMissingHeaderPath] = useState(false)

  const steps = useMemo(
    () => buildCmakeSteps(projectId, generator, outOfSource, missingHeaderPath),
    [projectId, generator, outOfSource, missingHeaderPath],
  )
  const player = useStepPlayer(steps.length, CMAKE_INTERVAL_MS)
  const { from, frac } = stepBlend(player.timeMs, CMAKE_INTERVAL_MS, steps.length - 1)
  const current = steps[from]
  const next = steps[Math.min(steps.length - 1, from + 1)]
  const project = CMAKE_PROJECTS[projectId]
  const shown = frac > 0.55 ? next : current
  const tokenFrom = STAGES[Math.min(current.stage, STAGES.length - 1)]
  const tokenTo = STAGES[Math.min(next.stage, STAGES.length - 1)]
  const tokenX = tokenFrom.x + (tokenTo.x - tokenFrom.x) * frac + BOX_W / 2
  const tokenY = 148

  useEffect(() => {
    player.reset()
    // Reset only when the scenario changes; player.reset is stable.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId, generator, outOfSource, missingHeaderPath])

  const events = eventsThrough(
    steps.map((step) => ({ id: step.id, text: step.event })),
    from,
  )

  return (
    <PlayerShell
      title="CMake 从 CMakeLists.txt 到可执行文件"
      caption={frac > 0.08 && from < steps.length - 1 ? next.caption : current.caption}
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
        <div style={{ display: 'grid', gap: 10 }}>
          <div>
            <Text strong>工程 </Text>
            <Segmented
              value={projectId}
              onChange={(value) => setProjectId(value as CmakeProjectId)}
              options={[
                { label: 'hello0', value: 'hello0' },
                { label: 'hello1', value: 'hello1' },
                { label: 'hello2', value: 'hello2' },
                { label: 'hello3', value: 'hello3' },
              ]}
            />
          </div>
          <div>
            <Text strong>生成器 </Text>
            <Segmented
              value={generator}
              onChange={(value) => setGenerator(value as CmakeGenerator)}
              options={[
                { label: 'Ninja', value: 'Ninja' },
                { label: 'Unix Makefiles', value: 'Unix Makefiles' },
              ]}
            />
          </div>
          <label style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Switch checked={outOfSource} onChange={setOutOfSource} />
            <span>在 build/ 中配置，Lab 0 写法是 cmake .. -G "Ninja"</span>
          </label>
          <label style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <Switch
              checked={missingHeaderPath}
              onChange={setMissingHeaderPath}
              disabled={!project.needsSearchPath}
            />
            <span>
              去掉头文件搜索路径
              {project.needsSearchPath ? '' : '（hello0 / hello1 不依赖这项）'}
            </span>
          </label>
        </div>
      }
      canvas={
        <svg viewBox="0 0 720 380" role="img" aria-label="CMake 构建步骤图">
          <rect x="0" y="0" width="720" height="380" fill="#fbfdff" />
          <text x="16" y="24" fontSize="15" fill="#0f3d68">
            {project.title} · {generator}
          </text>
          {STAGES.map((stage, index) => {
            const active = shown.stage === index
            const done = shown.stage > index && !shown.failed
            const failed = shown.failed && index === 3
            return (
              <g key={stage.label}>
                <rect
                  x={stage.x}
                  y="48"
                  width={BOX_W}
                  height="76"
                  rx="8"
                  fill={boxFill(active, shown.failed, done)}
                  stroke={failed ? '#c0392b' : active ? '#0f3d68' : '#9bb0c3'}
                  strokeWidth={active ? 2.5 : 1.2}
                />
                <text x={stage.x + BOX_W / 2} y="80" fontSize="13" fill="#16324f" textAnchor="middle">
                  {stage.label}
                </text>
                <text x={stage.x + BOX_W / 2} y="102" fontSize="12" fill="#3d5a73" textAnchor="middle">
                  {index === 0
                    ? project.id
                    : index === 2
                      ? shown.generated[0] ?? '尚未生成'
                      : index === 4
                        ? shown.runnable
                          ? 'hello'
                          : '尚未链接'
                        : index === 5
                          ? shown.runnable && shown.stage === 5
                            ? 'Hello World'
                            : '未运行'
                          : active
                            ? '当前'
                            : done
                              ? '完成'
                              : '等待'}
                </text>
                {index < STAGES.length - 1 ? (
                  <line
                    x1={stage.x + BOX_W}
                    y1="86"
                    x2={STAGES[index + 1].x}
                    y2="86"
                    stroke="#8aa0b5"
                    strokeWidth="2"
                  />
                ) : null}
                <line
                  x1={stage.x + BOX_W / 2}
                  y1="124"
                  x2={stage.x + BOX_W / 2}
                  y2="148"
                  stroke="#c5d3e0"
                  strokeWidth="1.5"
                />
              </g>
            )
          })}
          <line x1="64" y1="148" x2="644" y2="148" stroke="#8aa0b5" strokeWidth="2" />
          <g>
            <rect
              x={tokenX - 28}
              y={tokenY - 14}
              width="56"
              height="28"
              rx="6"
              fill={shown.failed ? '#c0392b' : '#0f3d68'}
            />
            <text x={tokenX} y={tokenY + 5} fontSize="12" fill="#fff" textAnchor="middle">
              {shown.failed ? '失败' : '进行'}
            </text>
          </g>
          <text x="16" y="196" fontSize="13" fill="#0f3d68">
            源文件
          </text>
          {project.sources.map((name, index) => (
            <text key={name} x="16" y={218 + index * 20} fontSize="13" fill="#234">
              {name}
            </text>
          ))}
          <text x="250" y="196" fontSize="13" fill="#0f3d68">
            构建产物
          </text>
          {(shown.generated.length > 0 ? shown.generated : ['（空）']).map((name, index) => (
            <text key={name} x="250" y={218 + index * 20} fontSize="13" fill="#234">
              {name}
            </text>
          ))}
          {(shown.built.length > 0 ? shown.built : []).map((name, index) => (
            <text key={name} x="250" y={258 + index * 20} fontSize="13" fill="#234">
              {name}
            </text>
          ))}
          <text x="500" y="196" fontSize="13" fill="#0f3d68">
            当前结果
          </text>
          <text x="500" y="218" fontSize="13" fill={shown.failed ? '#c0392b' : '#234'}>
            {shown.failed ? '编译失败' : shown.runnable ? '已得到 hello' : '构建尚未完成'}
          </text>
          <text x="500" y="240" fontSize="13" fill="#234">
            {shown.failed ? '没有可执行文件' : shown.stage === 5 ? '输出 Hello World' : '等待后续步骤'}
          </text>
          <text x="16" y="364" fontSize="12" fill="#4a6278">
            色块表示阶段，下方标记沿轨道移动。窄屏下可横滑画布。
          </text>
        </svg>
      }
    />
  )
}
