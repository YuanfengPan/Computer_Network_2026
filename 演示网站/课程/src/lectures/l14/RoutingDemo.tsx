import { useEffect, useMemo, useState } from 'react'
import { Segmented, Switch, Table, Tag } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { eventsUpTo, lerp, segment } from './motion'

type Scene = 'dv' | 'dijkstra' | 'bgp'

const DV_STEPS = [
  { x: ['0', '2', '7'], y: ['2', '0', '1'], z: ['7', '1', '0'], note: '初始：每个结点只知道到邻居的代价' },
  { x: ['0', '2', '3'], y: ['2', '0', '1'], z: ['3', '1', '0'], note: '第一轮交换后，x 与 z 更新到对方的距离' },
  { x: ['0', '2', '3'], y: ['2', '0', '1'], z: ['3', '1', '0'], note: '距离向量收敛' },
]

const COUNT_STEPS = [
  { xy: '4', yx: '4', zx: '5', note: '链路 x-y 代价仍为 4。y 到 x 为 4，z 到 x 为 5' },
  { xy: '60', yx: '4', zx: '5', note: 'x-y 代价增大为 60，距离尚未按新代价更新' },
  { xy: '60', yx: '6', zx: '5', note: 'y 计算 Dy(x)=min{60+0, 1+5}=6，并通知邻居' },
  { xy: '60', yx: '6', zx: '7', note: 'z 听到 y 的新距离，Dz(x)=1+6=7' },
  { xy: '60', yx: '8', zx: '7', note: 'y 再根据 z 更新，Dy(x)=min{60, 1+7}=8，无穷计数开始' },
]

const POISON_STEPS = [
  { xy: '4', yx: '4', zx: '5', note: '收敛时 y 到 x 走直连，距离为 4' },
  { xy: '60', yx: '4', zx: '5', note: 'x-y 代价增大为 60。毒性逆转让 z 向 y 通告到 x 的距离为无穷' },
  { xy: '60', yx: '60', zx: '∞', note: 'y 只能走直连，Dy(x)=min{60+0, 1+∞}=60' },
]

const DIJKSTRA = [
  { set: 'u', dv: '7,u', dw: '3,u', dx: '5,u', dy: '∞', dz: '∞' },
  { set: 'u,w', dv: '6,w', dw: '3,u', dx: '5,u', dy: '11,w', dz: '∞' },
  { set: 'u,w,x', dv: '6,w', dw: '3,u', dx: '5,u', dy: '11,w', dz: '14,x' },
  { set: 'u,w,x,v', dv: '6,w', dw: '3,u', dx: '5,u', dy: '10,v', dz: '14,x' },
  { set: 'u,w,x,v,y', dv: '6,w', dw: '3,u', dx: '5,u', dy: '10,v', dz: '12,y' },
  { set: 'u,w,x,v,y,z', dv: '6,w', dw: '3,u', dx: '5,u', dy: '10,v', dz: '12,y' },
]

const DIJKSTRA_NODES = [
  { id: 'u', x: 78, y: 196, lx: 16, ly: 236 },
  { id: 'x', x: 280, y: 56, lx: 248, ly: 22 },
  { id: 'w', x: 280, y: 196, lx: 300, ly: 168 },
  { id: 'v', x: 280, y: 340, lx: 248, ly: 382 },
  { id: 'y', x: 500, y: 196, lx: 478, ly: 252 },
  { id: 'z', x: 650, y: 196, lx: 628, ly: 252 },
]

const DIJKSTRA_EDGES = [
  { a: 'u', b: 'w', cost: '3', cx: 168, cy: 184 },
  { a: 'u', b: 'x', cost: '5', cx: 150, cy: 108 },
  { a: 'u', b: 'v', cost: '7', cx: 150, cy: 286 },
  { a: 'w', b: 'x', cost: '4', cx: 292, cy: 128 },
  { a: 'w', b: 'v', cost: '3', cx: 292, cy: 272 },
  { a: 'w', b: 'y', cost: '8', cx: 378, cy: 184 },
  { a: 'x', b: 'y', cost: '7', cx: 400, cy: 108 },
  { a: 'x', b: 'z', cost: '9', cx: 470, cy: 96 },
  { a: 'v', b: 'y', cost: '4', cx: 400, cy: 292 },
  { a: 'y', b: 'z', cost: '2', cx: 566, cy: 184 },
]

export function RoutingDemo({ onState }: { onState: (state: string) => void }) {
  const [scene, setScene] = useState<Scene>('dv')
  const [breakLink, setBreakLink] = useState(false)
  const [poison, setPoison] = useState(false)
  const durationMs = scene === 'bgp' ? 14000 : scene === 'dijkstra' ? 15000 : breakLink ? 16000 : 12000
  const player = useTimelinePlayer(durationMs, 250)
  const timeMs = player.timeMs

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, breakLink, poison, durationMs])

  const dvIndex = Math.min(DV_STEPS.length - 1, Math.floor(timeMs / 3500))
  const countIndex = Math.min(COUNT_STEPS.length - 1, Math.floor(timeMs / 2800))
  const poisonIndex = Math.min(POISON_STEPS.length - 1, Math.floor(timeMs / 4000))
  const dijIndex = Math.min(DIJKSTRA.length - 1, Math.floor(timeMs / 2200))

  const stateId = useMemo(() => {
    if (scene === 'dijkstra') return dijIndex >= DIJKSTRA.length - 1 ? 'l14-dijkstra-done' : `l14-dijkstra-${dijIndex}`
    if (scene === 'bgp') {
      if (timeMs >= 11000) return 'l14-bgp-chosen'
      if (timeMs >= 6000) return 'l14-bgp-as2'
      return 'l14-bgp-as3'
    }
    if (!breakLink) return dvIndex >= 2 ? 'l14-dv-converged' : 'l14-dv-running'
    if (poison) return poisonIndex >= 2 ? 'l14-poison' : 'l14-poison-running'
    return countIndex >= 4 ? 'l14-count' : 'l14-count-running'
  }, [breakLink, countIndex, dijIndex, dvIndex, poison, poisonIndex, scene, timeMs])

  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const caption = (() => {
    if (scene === 'dijkstra') {
      const row = DIJKSTRA[dijIndex]
      return `Dijkstra 以 u 为源。当前已确定集合 N' = {${row?.set}}。结点标签随每一步加入而更新。`
    }
    if (scene === 'bgp') {
      if (timeMs < 4000) return 'AS3 的 3a 经 eBGP 向 AS2 的 2c 通告路径 AS3,X。'
      if (timeMs < 8000) return 'AS2 接受该路径，经 iBGP 在域内传播，再由 2a 向 AS1 通告 AS2,AS3,X。'
      if (timeMs < 11500) return 'AS1 的 1c 同时可能从 3a 学到更短的 AS3,X，并按策略选择。'
      return '1c 选择路径 AS3,X，并在 AS1 内用 iBGP 通告。'
    }
    if (!breakLink) return DV_STEPS[dvIndex]?.note ?? ''
    if (poison) return POISON_STEPS[poisonIndex]?.note ?? ''
    return COUNT_STEPS[countIndex]?.note ?? ''
  })()

  const events =
    scene === 'dijkstra'
      ? eventsUpTo(
          timeMs,
          DIJKSTRA.map((row, index) => ({ at: index * 2200, id: `d${index}`, text: `N' = {${row.set}}，D(z)=${row.dz}` })),
        )
      : scene === 'bgp'
        ? eventsUpTo(timeMs, [
            { at: 400, id: 'b1', text: '3a 向 2c 通告 AS3,X' },
            { at: 4200, id: 'b2', text: '2c 接受路径并在 AS2 内传播' },
            { at: 7000, id: 'b3', text: '2a 向 1c 通告 AS2,AS3,X' },
            { at: 10000, id: 'b4', text: '1c 也可从 3a 学到 AS3,X' },
            { at: 12000, id: 'b5', text: '1c 按最短 AS-PATH 选择 AS3,X' },
          ])
        : eventsUpTo(timeMs, [
            { at: 400, id: 'v1', text: '邻居开始交换距离向量' },
            { at: 4000, id: 'v2', text: '结点用 Bellman-Ford 方程更新' },
            { at: 2800, id: 'v3', text: breakLink ? '链路 x-y 代价由 4 增大为 60' : '距离向量收敛' },
            { at: 11200, id: 'v4', text: breakLink ? (poison ? '毒性逆转后 y 改走直连，距离变为 60' : 'y 与 z 开始无穷计数') : '各结点距离不再变化' },
          ])

  const dvRows = !breakLink
    ? [
        { key: 'x', node: 'x', dist: DV_STEPS[dvIndex]?.x.join(' / ') },
        { key: 'y', node: 'y', dist: DV_STEPS[dvIndex]?.y.join(' / ') },
        { key: 'z', node: 'z', dist: DV_STEPS[dvIndex]?.z.join(' / ') },
      ]
    : poison
      ? [
          { key: 'xy', node: 'x-y 代价', dist: POISON_STEPS[poisonIndex]?.xy },
          { key: 'y', node: 'y 到 x', dist: POISON_STEPS[poisonIndex]?.yx },
          { key: 'z', node: 'z 向 y 通告的到 x 距离', dist: POISON_STEPS[poisonIndex]?.zx },
        ]
      : [
          { key: 'xy', node: 'x-y 代价', dist: COUNT_STEPS[countIndex]?.xy },
          { key: 'y', node: 'y 到 x', dist: COUNT_STEPS[countIndex]?.yx },
          { key: 'z', node: 'z 到 x', dist: COUNT_STEPS[countIndex]?.zx },
        ]

  const dij = DIJKSTRA[dijIndex]
  const msgX = lerp(80, 300, segment(timeMs % 3500, 200, 2800))

  return (
    <PlayerShell
      title="距离向量、Dijkstra 与 BGP 通告"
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
          <Segmented
            value={scene}
            onChange={(value) => setScene(value as Scene)}
            options={[
              { label: '距离向量', value: 'dv' },
              { label: 'Dijkstra', value: 'dijkstra' },
              { label: 'BGP', value: 'bgp' },
            ]}
          />
          {scene === 'dv' ? (
            <>
              <Switch checked={breakLink} onChange={setBreakLink} checkedChildren="增大 x-y 代价" unCheckedChildren="链路正常" />
              <Switch checked={poison} onChange={setPoison} disabled={!breakLink} checkedChildren="毒性逆转" unCheckedChildren="无毒性逆转" />
            </>
          ) : null}
        </div>
      }
      events={events}
      canvas={
        <div>
          <svg viewBox="0 0 720 400" width={720} height={400} role="img" aria-label="路由算法过程" data-demo-state={stateId}>
            <rect x="8" y="8" width="704" height="384" rx="10" fill="#f4f8f4" stroke="#b7cbb8" />
            {scene === 'dv' ? (
              <>
                {[
                  { id: 'x', x: 90, y: 90 },
                  { id: 'y', x: 300, y: 90 },
                  { id: 'z', x: 520, y: 90 },
                ].map((node) => (
                  <g key={node.id}>
                    <circle cx={node.x} cy={node.y} r="28" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={node.x - 6} y={node.y + 6} fontSize="18" fontWeight="700">
                      {node.id}
                    </text>
                  </g>
                ))}
                <line x1="118" y1="90" x2="272" y2="90" stroke={breakLink && timeMs >= 2800 ? '#a33' : '#0f3d68'} strokeWidth="3" />
                <text x="175" y="78" fontSize="15">{breakLink ? (poison ? POISON_STEPS[poisonIndex]?.xy : COUNT_STEPS[countIndex]?.xy) : '2'}</text>
                <line x1="328" y1="90" x2="492" y2="90" stroke="#0f3d68" strokeWidth="3" />
                <text x="400" y="78" fontSize="15">1</text>
                <line x1="110" y1="118" x2="500" y2="118" stroke="#0f3d68" strokeWidth="2" />
                <text x="300" y="142" fontSize="15">x-z 代价 {breakLink ? '50' : '7'}</text>
                {!breakLink ? (
                  <>
                    <text x="48" y="178" fontSize="14">x 到 z：{DV_STEPS[dvIndex]?.x[2]}</text>
                    <text x="258" y="178" fontSize="14">y 到 z：{DV_STEPS[dvIndex]?.y[2]}</text>
                    <text x="478" y="178" fontSize="14">z 到 x：{DV_STEPS[dvIndex]?.z[0]}</text>
                  </>
                ) : poison ? (
                  <>
                    <text x="48" y="178" fontSize="14">x-y 代价 {POISON_STEPS[poisonIndex]?.xy}</text>
                    <text x="230" y="178" fontSize="14">y 到 x：{POISON_STEPS[poisonIndex]?.yx}</text>
                    <text x="430" y="178" fontSize="14">z 向 y 通告：{POISON_STEPS[poisonIndex]?.zx}</text>
                  </>
                ) : (
                  <>
                    <text x="48" y="178" fontSize="14">x-y 代价 {COUNT_STEPS[countIndex]?.xy}</text>
                    <text x="230" y="178" fontSize="14">y 到 x：{COUNT_STEPS[countIndex]?.yx}</text>
                    <text x="430" y="178" fontSize="14">z 到 x：{COUNT_STEPS[countIndex]?.zx}</text>
                  </>
                )}
                <g transform={`translate(${msgX} 230)`}>
                  <rect width="120" height="40" rx="6" fill="#ffe8b0" stroke="#0f3d68" />
                  <text x="8" y="25" fontSize="14" fontWeight="700">距离向量</text>
                </g>
              </>
            ) : null}
            {scene === 'dijkstra' ? (
              <>
                {DIJKSTRA_EDGES.map((edge) => {
                  const from = DIJKSTRA_NODES.find((node) => node.id === edge.a)
                  const to = DIJKSTRA_NODES.find((node) => node.id === edge.b)
                  if (!from || !to) return null
                  return (
                    <g key={`${edge.a}-${edge.b}`}>
                      <line x1={from.x} y1={from.y} x2={to.x} y2={to.y} stroke="#0f3d68" strokeWidth="2" />
                      <text x={edge.cx} y={edge.cy} fontSize="14" fontWeight="700">
                        {edge.cost}
                      </text>
                    </g>
                  )
                })}
                {DIJKSTRA_NODES.map((node) => {
                  const settled = dij?.set.split(',').includes(node.id)
                  const label =
                    node.id === 'v' ? dij?.dv : node.id === 'w' ? dij?.dw : node.id === 'x' ? dij?.dx : node.id === 'y' ? dij?.dy : node.id === 'z' ? dij?.dz : '0,u'
                  return (
                    <g key={node.id}>
                      <circle cx={node.x} cy={node.y} r="26" fill={settled ? '#d9f2d0' : '#fff'} stroke="#0f3d68" strokeWidth="2" />
                      <text x={node.x - 6} y={node.y + 6} fontSize="18" fontWeight="700">
                        {node.id}
                      </text>
                      <text x={node.lx} y={node.ly} fontSize="13">
                        {label}
                      </text>
                    </g>
                  )
                })}
              </>
            ) : null}
            {scene === 'bgp' ? (
              <>
                {[
                  { x: 40, title: 'AS1', sub: '1c' },
                  { x: 270, title: 'AS2', sub: '2c / 2a' },
                  { x: 500, title: 'AS3', sub: '3a 与网络 X' },
                ].map((box) => (
                  <g key={box.title}>
                    <rect x={box.x} y="70" width="170" height="90" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={box.x + 16} y="108" fontSize="18" fontWeight="700">{box.title}</text>
                    <text x={box.x + 16} y="134" fontSize="14">{box.sub}</text>
                  </g>
                ))}
                {timeMs < 5000 ? (
                  <g transform={`translate(${lerp(500, 300, segment(timeMs, 400, 4200))} 190)`}>
                    <rect width="150" height="42" rx="6" fill="#ffe8b0" stroke="#0f3d68" />
                    <text x="8" y="26" fontSize="14" fontWeight="700">AS3,X</text>
                  </g>
                ) : null}
                {timeMs >= 5000 && timeMs < 10000 ? (
                  <g transform={`translate(${lerp(300, 60, segment(timeMs, 5200, 9200))} 190)`}>
                    <rect width="160" height="42" rx="6" fill="#d6e8ff" stroke="#0f3d68" />
                    <text x="8" y="26" fontSize="14" fontWeight="700">AS2,AS3,X</text>
                  </g>
                ) : null}
                {timeMs >= 10000 ? (
                  <g transform={`translate(${lerp(500, 60, segment(timeMs, 10200, 13200))} 250)`}>
                    <rect width="150" height="42" rx="6" fill="#d9f2d0" stroke="#0f3d68" />
                    <text x="8" y="26" fontSize="14" fontWeight="700">AS3,X</text>
                  </g>
                ) : null}
              </>
            ) : null}
          </svg>
          <div style={{ marginTop: 8 }}>
            {scene === 'dv' ? (
              <>
                <Tag>距离向量表随交换轮次更新</Tag>
                <Table
                  size="small"
                  pagination={false}
                  dataSource={dvRows}
                  columns={[
                    { title: '结点', dataIndex: 'node' },
                    { title: breakLink ? '到 x 的距离' : '到 x / y / z 的距离', dataIndex: 'dist' },
                  ]}
                />
              </>
            ) : null}
            {scene === 'dijkstra' ? (
              <>
                <Tag>已确定集合与距离标签同步变化</Tag>
                <Table
                  size="small"
                  pagination={false}
                  dataSource={[{ key: 'n', set: dij?.set, dz: dij?.dz }]}
                  columns={[
                    { title: "N'", dataIndex: 'set' },
                    { title: 'D(z), p(z)', dataIndex: 'dz' },
                  ]}
                />
              </>
            ) : null}
          </div>
        </div>
      }
    />
  )
}
