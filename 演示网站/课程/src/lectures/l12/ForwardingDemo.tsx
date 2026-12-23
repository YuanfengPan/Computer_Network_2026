import { useEffect, useMemo, useState } from 'react'
import { Radio, Switch, Table, Tag } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { eventsUpTo, lerp, segment } from './motion'

const DESTINATIONS = {
  a: {
    id: 'a',
    label: '目的 A：…00011000 10101010',
    bits: '11001000 00010111 00011000 10101010',
    port: 1,
    miss: false,
  },
  b: {
    id: 'b',
    label: '目的 B：…00010110 10100001',
    bits: '11001000 00010111 00010110 10100001',
    port: 0,
    miss: false,
  },
  miss: {
    id: 'miss',
    label: '查表失败：无匹配前缀',
    bits: '11001000 00010111 00100000 00000001',
    port: -1,
    miss: true,
  },
} as const

type DestKey = keyof typeof DESTINATIONS

const TABLE = [
  { key: '0', prefix: '11001000 00010111 00010*** *********', port: '0' },
  { key: '1', prefix: '11001000 00010111 00011000 *********', port: '1' },
  { key: '2', prefix: '11001000 00010111 00011*** *********', port: '2' },
  { key: '3', prefix: '其他 / 默认', port: '3' },
]

function matchRows(dest: DestKey): string[] {
  if (dest === 'a') return ['1', '2']
  if (dest === 'b') return ['0']
  return []
}

export function ForwardingDemo({ onState }: { onState: (state: string) => void }) {
  const [dest, setDest] = useState<DestKey>('a')
  const [hol, setHol] = useState(false)
  const durationMs = hol ? 14000 : 12000
  const player = useTimelinePlayer(durationMs, 250)
  const timeMs = player.timeMs
  const chosen = DESTINATIONS[dest]
  const matched = matchRows(dest)

  useEffect(() => {
    player.reset()
    // Reset only when the scenario controls change. The player object is recreated each render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dest, hol, durationMs])

  const stateId = useMemo(() => {
    if (hol) {
      if (timeMs >= 4200 && timeMs < 9800) return 'l12-hol'
      if (timeMs >= 12000) return 'l12-hol-cleared'
      return 'l12-hol-start'
    }
    if (chosen.miss && timeMs >= 4200) return 'l12-dropped'
    if (timeMs >= 11000) return 'l12-forwarded'
    if (timeMs >= 4600) return 'l12-in-fabric'
    if (timeMs >= 4000) return 'l12-matched'
    if (timeMs >= 1400) return 'l12-matching'
    return 'l12-idle'
  }, [chosen.miss, hol, timeMs])

  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const arrive = segment(timeMs, 0, 1400)
  const lookup = segment(timeMs, 1400, 4000)
  const cross = segment(timeMs, 4600, 8000)
  const leave = segment(timeMs, 8000, 11200)
  const drop = chosen.miss ? segment(timeMs, 4000, 5600) : 0

  const inputY = 96
  const outputY = chosen.miss ? inputY : 88 + chosen.port * 78
  const packetX = chosen.miss
    ? lerp(40, 168, arrive)
    : timeMs < 4000
      ? lerp(40, 168, arrive)
      : timeMs < 4600
        ? 168
        : timeMs < 8000
          ? lerp(200, 360, cross)
          : lerp(360, 528, leave)
  const packetY = chosen.miss || timeMs < 4600 ? inputY : timeMs < 8000 ? lerp(inputY, outputY, cross) : outputY
  const ttl = timeMs >= 4000 && !chosen.miss && !hol ? 62 : 63
  const showPacket = hol ? false : !(chosen.miss && drop >= 1)
  const highlightPort = !hol && lookup >= 1 && !chosen.miss ? chosen.port : hol && timeMs >= 4200 && timeMs < 9800 ? 2 : -1

  const red1 = segment(timeMs, 800, 2800)
  const red2 = segment(timeMs, 1200, 3200)
  const clear = segment(timeMs, 9800, 13000)
  const greenBlocked = hol && timeMs >= 4200 && timeMs < 9800

  const caption = hol
    ? timeMs < 3200
      ? '两个输入端口的红色分组都要去输出端口 2。绿色分组排在输入端口 1 的红色分组后面，它要去空闲的输出端口 0。'
      : timeMs < 9800
        ? '输出端口 2 正忙。输入端口 1 的队头红色分组等待，后面的绿色分组即使输出端口 0 空闲也不能越过队头，这就是排头阻塞。'
        : '队头红色分组进入交换结构后，绿色分组才得以离开输入队列，前往输出端口 0。'
    : chosen.miss
      ? timeMs < 4000
        ? '数据报进入输入端口。转发表按最长前缀匹配查找，当前目的地址没有匹配项。'
        : '查询失败，路由器丢弃该数据报，分组不再进入交换结构。'
      : timeMs < 1400
        ? '数据报到达输入端口 1，链路层解封装后读取目的地址。'
        : timeMs < 4000
          ? `正在做最长前缀匹配。目的地址 ${chosen.bits} 命中后选择输出端口 ${chosen.port}。`
          : timeMs < 4600
            ? `最长前缀匹配完成，输出端口 ${chosen.port} 已被选中。查询成功后 TTL 已由 63 减为 62，分组尚未进入交换结构。`
            : timeMs < 10500
              ? `分组仍在交换结构中，正前往输出端口 ${chosen.port}。TTL 已是 62。`
              : timeMs < 11000
                ? `分组已离开交换结构，正在进入输出端口 ${chosen.port}。TTL 保持 62。`
                : `分组已到达输出端口 ${chosen.port}。输出端口完成链路层封装并发送，TTL 为 62。`

  const events = hol
    ? eventsUpTo(timeMs, [
        { at: 800, id: 'h1', text: '输入端口 1 收到红色分组，目的输出端口 2' },
        { at: 1200, id: 'h2', text: '输入端口 2 收到红色分组，同样去往输出端口 2' },
        { at: 2000, id: 'h3', text: '输入端口 1 队列后方到达绿色分组，目的输出端口 0' },
        { at: 4200, id: 'h4', text: '输出端口 2 忙碌，绿色分组遭遇排头阻塞' },
        { at: 9800, id: 'h5', text: '队头红色分组离开后，绿色分组开始前往输出端口 0' },
      ])
    : eventsUpTo(
        timeMs,
        chosen.miss
          ? [
              { at: 200, id: 'e1', text: '数据报进入输入端口 1' },
              { at: 1600, id: 'e2', text: '输入端口查询转发表' },
              { at: 4000, id: 'e3', text: '最长前缀匹配失败' },
              { at: 4000, id: 'e4', text: '丢弃数据报' },
              { at: 10400, id: 'e5', text: '输入队列恢复空闲' },
            ]
          : [
              { at: 200, id: 'e1', text: '数据报进入输入端口 1' },
              { at: 1600, id: 'e2', text: '输入端口查询转发表' },
              { at: 4000, id: 'e3', text: `最长前缀匹配选择端口 ${chosen.port}` },
              { at: 4000, id: 'e4', text: 'TTL 减 1，重算首部校验和' },
              { at: 4600, id: 'e5', text: '分组进入交换结构' },
              { at: 11000, id: 'e6', text: `输出端口 ${chosen.port} 完成链路层封装并发送` },
            ],
      )

  return (
    <PlayerShell
      title="路由器转发、最长前缀匹配与排头阻塞"
      caption={caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      params={
        <div style={{ display: 'grid', gap: 8 }}>
          <Radio.Group
            value={dest}
            onChange={(event) => setDest(event.target.value as DestKey)}
            optionType="button"
            options={[
              { label: '目的 A', value: 'a' },
              { label: '目的 B', value: 'b' },
              { label: '查表失败', value: 'miss' },
            ]}
          />
          <Switch checked={hol} onChange={setHol} checkedChildren="排头阻塞" unCheckedChildren="单分组转发" />
        </div>
      }
      events={events}
      canvas={
        <div>
          <svg viewBox="0 0 720 470" width={720} height={470} role="img" aria-label="路由器转发画布" data-demo-state={stateId}>
            <rect x="8" y="8" width="704" height="454" rx="10" fill="#f7fbff" stroke="#9db7d1" />
            <text x="24" y="36" fontSize="16" fontWeight="700" fill="#0f3d68">
              路由器数据平面
            </text>
            <text x="24" y="58" fontSize="14" fill="#334">
              {hol ? '场景：两个输入争用同一输出' : `目的地址 ${chosen.bits}`}
            </text>

            {[0, 1, 2].map((port) => (
              <g key={`in-${port}`}>
                <rect x="16" y={78 + port * 78} width="140" height="66" rx="8" fill="#fff" stroke="#1d4e89" strokeWidth="2" />
                <text x="28" y={100 + port * 78} fontSize="15" fontWeight="700">
                  输入端口 {port + 1}
                </text>
                <text x="28" y={122 + port * 78} fontSize="13" fill="#445">
                  队列
                </text>
              </g>
            ))}

            <rect x="292" y="90" width="190" height="300" rx="10" fill="#eef4ea" stroke="#3d6b4f" strokeWidth="2" />
            <text x="306" y="118" fontSize="16" fontWeight="700" fill="#245c38">
              交换结构 Crossbar
            </text>
            <text x="306" y="142" fontSize="13" fill="#245c38">
              不重叠路径可并行
            </text>

            {[0, 1, 2, 3].map((port) => (
              <g key={`out-${port}`}>
                <rect
                  x="516"
                  y={78 + port * 78}
                  width="180"
                  height="66"
                  rx="8"
                  fill={highlightPort === port ? '#fff4d6' : '#fff'}
                  stroke={highlightPort === port ? '#c47b00' : '#1d4e89'}
                  strokeWidth="2"
                />
                <text x="530" y={108 + port * 78} fontSize="15" fontWeight="700">
                  输出端口 {port}
                </text>
                <text x="530" y={130 + port * 78} fontSize="13" fill="#445">
                  {highlightPort === port ? (hol ? '输出端口忙碌' : '最长前缀选中') : '等待或发送'}
                </text>
              </g>
            ))}

            {!hol && showPacket ? (
              <g transform={`translate(${packetX} ${packetY})`}>
                <rect width="118" height="46" rx="6" fill={chosen.miss && timeMs >= 4000 ? '#f8d0d0' : '#d6e8ff'} stroke="#0f3d68" />
                <text x="8" y="20" fontSize="14" fontWeight="700">
                  {chosen.miss && timeMs >= 4000 ? '丢弃' : '数据报 P1'}
                </text>
                <text x="8" y="38" fontSize="13">
                  TTL {ttl} · 端口 {chosen.miss ? '—' : chosen.port}
                </text>
              </g>
            ) : null}

            {hol ? (
              <>
                <g transform={`translate(${timeMs < 9800 ? lerp(168, 176, red1) : lerp(176, 528, clear)} ${timeMs < 9800 ? 88 : lerp(88, 248, clear)})`}>
                  <rect width="108" height="32" rx="6" fill="#f4c7c3" stroke="#8a1c1c" />
                  <text x="8" y="21" fontSize="14" fontWeight="700">
                    红1→出2
                  </text>
                </g>
                <g transform={`translate(${timeMs < 11000 ? lerp(168, 176, red2) : lerp(176, 528, segment(timeMs, 11000, 13500))} ${timeMs < 11000 ? 168 : lerp(168, 248, segment(timeMs, 11000, 13500))})`}>
                  <rect width="108" height="32" rx="6" fill="#f4c7c3" stroke="#8a1c1c" />
                  <text x="8" y="21" fontSize="14" fontWeight="700">
                    红2→出2
                  </text>
                </g>
                <g transform={`translate(${greenBlocked || timeMs < 4200 ? lerp(168, 176, segment(timeMs, 2000, 4000)) : lerp(176, 528, clear)} ${greenBlocked || timeMs < 4200 ? 122 : lerp(122, 96, clear)})`}>
                  <rect width="108" height="28" rx="6" fill="#cfead3" stroke="#1f7a3a" />
                  <text x="8" y="19" fontSize="14" fontWeight="700">
                    绿→出0
                  </text>
                </g>
                {greenBlocked ? (
                  <text x="168" y="430" fontSize="16" fontWeight="700" fill="#8a1c1c">
                    排头阻塞：绿分组被队头挡住，输出 0 空闲
                  </text>
                ) : null}
              </>
            ) : null}

            {!hol && lookup > 0 && lookup < 1 ? (
              <text x="292" y="430" fontSize="15" fill="#0f3d68">
                匹配进度 {Math.round(lookup * 100)}%
              </text>
            ) : null}
          </svg>
          <div style={{ marginTop: 8 }}>
            <Tag>转发表随查找过程更新高亮</Tag>
            <Table
              size="small"
              pagination={false}
              dataSource={TABLE}
              columns={[
                { title: '目的前缀', dataIndex: 'prefix' },
                { title: '输出端口', dataIndex: 'port', width: 100 },
                {
                  title: '本步',
                  key: 'hit',
                  render: (_, row) => {
                    if (hol || lookup <= 0) return '—'
                    if (chosen.miss) return lookup >= 1 ? '未命中' : '比较中'
                    if (!matched.includes(row.key)) return lookup >= 1 ? '未选' : '比较中'
                    if (lookup < 1) return '比较中'
                    return row.port === String(chosen.port) ? '最长匹配' : '较短匹配'
                  },
                },
              ]}
            />
          </div>
        </div>
      }
    />
  )
}
