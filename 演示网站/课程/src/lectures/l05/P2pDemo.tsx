import { useEffect, useState, type ReactNode } from 'react'
import { InputNumber, Progress, Segmented, Slider, Space, Switch, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import {
  buildBtScene,
  buildChordScene,
  buildDistScene,
  buildVodScene,
  type P2pMode,
} from './p2pScene'

const { Text } = Typography

function DistPlayer({
  n,
  onState,
  params,
}: {
  n: number
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildDistScene(n, 0)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildDistScene(n, player.timeMs)
  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])
  return (
    <PlayerShell
      title="C/S 与 P2P 文件分发"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      events={scene.events.map((event) => ({ id: event.id, text: event.text }))}
      params={params}
      canvas={
        <div>
          <svg viewBox="0 0 720 320" width={720} height={320} role="img" aria-label="文件分发对比动画">
            <rect width={720} height={320} fill="#f9f0ff" />
            <text x={24} y={36} fontSize={16} fontWeight={700}>
              C/S：服务器上传 N 次
            </text>
            <rect x={24} y={52} width={300} height={18} fill="#efdbff" />
            <rect x={24} y={52} width={300 * scene.csProgress} height={18} fill="#722ed1" />
            <text x={24} y={100} fontSize={14}>
              下界 {scene.csBound.toFixed(0)} 秒
            </text>
            <text x={380} y={36} fontSize={16} fontWeight={700}>
              P2P：结点也上传
            </text>
            <rect x={380} y={52} width={300} height={18} fill="#d3f261" />
            <rect x={380} y={52} width={300 * scene.p2pProgress} height={18} fill="#5b8c00" />
            <text x={380} y={100} fontSize={14}>
              下界 {scene.p2pBound.toFixed(1)} 秒
            </text>
            {scene.packets.map((packet) => (
              <g key={packet.id} transform={`translate(${packet.x + 40}, ${packet.y + 40})`}>
                <rect x={-62} y={-14} width={124} height={28} rx={6} fill="#fff" stroke="#333" />
                <text textAnchor="middle" y={5} fontSize={13}>
                  {packet.label}
                </text>
              </g>
            ))}
            <text x={24} y={300} fontSize={14}>
              N = {scene.n}。F=1000 Mb，us=10 Mb/s，dmin=10 Mb/s，每个结点 ui=1 Mb/s。
            </text>
          </svg>
          <Progress percent={Math.round(scene.p2pProgress * 100)} format={() => 'P2P 进度'} />
        </div>
      }
    />
  )
}

function BtPlayer({
  preferRare,
  onState,
  params,
}: {
  preferRare: boolean
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildBtScene(0, preferRare)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildBtScene(player.timeMs, preferRare)
  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])
  const peers = Object.entries(scene.inventories)
  return (
    <PlayerShell
      title="BitTorrent：稀缺块优先"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      events={scene.events.map((event) => ({ id: event.id, text: event.text }))}
      params={params}
      canvas={
        <svg viewBox="0 0 720 300" width={720} height={300} role="img" aria-label="BitTorrent 稀缺块动画">
          <rect width={720} height={300} fill="#fffbe6" />
          {peers.map(([name, chunks], index) => (
            <g key={name} transform={`translate(${30 + index * 170}, 40)`}>
              <rect width={150} height={110} rx={8} fill="#fff" stroke="#ad6800" />
              <text x={12} y={24} fontSize={16} fontWeight={700}>
                {name}
              </text>
              {[1, 2, 3, 4].map((chunk) => (
                <g key={chunk}>
                  <rect
                    x={12 + (chunk - 1) * 32}
                    y={44}
                    width={28}
                    height={28}
                    fill={chunks.includes(chunk) ? (chunk === scene.rarest ? '#fa8c16' : '#ffe58f') : '#f5f5f5'}
                    stroke="#333"
                  />
                  <text x={20 + (chunk - 1) * 32} y={63} fontSize={13}>
                    {chunk}
                  </text>
                </g>
              ))}
            </g>
          ))}
          {scene.packets.map((packet) => (
            <g key={packet.id} transform={`translate(${packet.x}, ${packet.y + 140})`}>
              <rect x={-50} y={-14} width={100} height={28} rx={6} fill="#ffd666" stroke="#333" />
              <text textAnchor="middle" y={5} fontSize={13}>
                {packet.label}
              </text>
            </g>
          ))}
          <text x={24} y={280} fontSize={14}>
            当前策略：{scene.unchoke}。橙色块是当前最稀缺块 {scene.rarest}。
          </text>
        </svg>
      }
    />
  )
}

function ChordPlayer({
  keyId,
  onState,
  params,
}: {
  keyId: number
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildChordScene(keyId, 0)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildChordScene(keyId, player.timeMs)
  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])
  const cx = 360
  const cy = 160
  const r = 100
  const rad = (scene.tokenAngle * Math.PI) / 180
  return (
    <PlayerShell
      title="Chord 环上查找"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      events={scene.events.map((event) => ({ id: event.id, text: event.text }))}
      params={params}
      canvas={
        <svg viewBox="0 0 720 320" width={720} height={320} role="img" aria-label="Chord 查找动画">
          <rect width={720} height={320} fill="#e6fffb" />
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#13c2c2" strokeWidth={4} />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((id) => {
            const angle = ((id / 8) * 360 - 90) * (Math.PI / 180)
            const x = cx + Math.cos(angle) * r
            const y = cy + Math.sin(angle) * r
            const active = id === 0 || id === 1 || id === 3
            return (
              <g key={id}>
                <circle cx={x} cy={y} r={active ? 16 : 8} fill={active ? '#08979c' : '#b5f5ec'} />
                <text x={x} y={y + 4} textAnchor="middle" fontSize={12} fill={active ? '#fff' : '#333'}>
                  {id}
                </text>
              </g>
            )
          })}
          <circle cx={cx + Math.cos(rad) * r} cy={cy + Math.sin(rad) * r} r={10} fill="#fa541c" />
          <text x={24} y={30} fontSize={16}>
            查找 key {scene.key}，后继结点 {scene.owner}
          </text>
          <text x={24} y={300} fontSize={14}>
            {scene.hopLabel}。橙色圆点是正在移动的查询。
          </text>
        </svg>
      }
    />
  )
}

function VodPlayer({
  jitter,
  onState,
  params,
}: {
  jitter: boolean
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildVodScene(0, jitter)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildVodScene(player.timeMs, jitter)
  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])
  const fillH = 160 * scene.buffer
  return (
    <PlayerShell
      title="点播缓冲：上升、阈值与停顿"
      caption={scene.caption}
      playing={player.playing}
      canStep={player.canStep}
      timeMs={player.timeMs}
      durationMs={player.durationMs}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      events={scene.events.map((event) => ({ id: event.id, text: event.text }))}
      params={params}
      canvas={
        <svg viewBox="0 0 720 300" width={720} height={300} role="img" aria-label="点播缓冲动画">
          <rect width={720} height={300} fill="#f0f5ff" />
          <text x={24} y={32} fontSize={16} fontWeight={700}>
            媒体服务器
          </text>
          <rect x={40} y={48} width={90} height={50} fill="#fff" stroke="#1d39c4" />
          <text x={430} y={32} fontSize={16} fontWeight={700}>
            客户端缓冲
          </text>
          <rect x={460} y={60} width={70} height={160} fill="#fff" stroke="#1d39c4" />
          <rect x={460} y={220 - fillH} width={70} height={fillH} fill={scene.stalled ? '#ff4d4f' : '#597ef7'} />
          <line x1={450} y1={220 - 160 * scene.high} x2={540} y2={220 - 160 * scene.high} stroke="#389e0d" strokeWidth={2} />
          <line x1={450} y1={220 - 160 * scene.low} x2={540} y2={220 - 160 * scene.low} stroke="#d48806" strokeWidth={2} />
          <text x={548} y={224 - 160 * scene.high} fontSize={13}>
            高阈值
          </text>
          <text x={548} y={224 - 160 * scene.low} fontSize={13}>
            低阈值
          </text>
          {scene.packets.map((packet) => (
            <g key={packet.id} transform={`translate(${packet.x}, ${packet.y})`}>
              <rect x={-46} y={-13} width={92} height={26} rx={6} fill="#adc6ff" stroke="#333" />
              <text textAnchor="middle" y={5} fontSize={13}>
                {packet.label}
              </text>
            </g>
          ))}
          <text x={24} y={280} fontSize={14}>
            缓冲 {(scene.buffer * 100).toFixed(0)}% · {scene.stalled ? '播放停顿' : scene.playing ? '正在播放' : '尚未开始播放'}
          </text>
        </svg>
      }
    />
  )
}

export function P2pDemo({ onState }: { onState: (id: string) => void }) {
  const [mode, setMode] = useState<P2pMode>('dist')
  const [n, setN] = useState(5)
  const [preferRare, setPreferRare] = useState(true)
  const [keyId, setKeyId] = useState(6)
  const [jitter, setJitter] = useState(true)

  return (
    <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
      <Segmented
        value={mode}
        options={[
          { label: '分发对比', value: 'dist' },
          { label: 'BitTorrent', value: 'bt' },
          { label: 'Chord', value: 'chord' },
          { label: '点播缓冲', value: 'vod' },
        ]}
        onChange={(value) => setMode(value as P2pMode)}
      />
      {mode === 'dist' ? (
        <DistPlayer
          key={n}
          n={n}
          onState={onState}
          params={
            <label>
              <Text>结点个数 N = {n}</Text>
              <Slider min={2} max={20} value={n} onChange={setN} />
            </label>
          }
        />
      ) : null}
      {mode === 'bt' ? (
        <BtPlayer
          key={String(preferRare)}
          preferRare={preferRare}
          onState={onState}
          params={
            <Space>
              <Text>稀缺块优先</Text>
              <Switch checked={preferRare} onChange={setPreferRare} />
            </Space>
          }
        />
      ) : null}
      {mode === 'chord' ? (
        <ChordPlayer
          key={keyId}
          keyId={keyId}
          onState={onState}
          params={
            <label>
              <Text>查找关键字</Text>
              <InputNumber min={0} max={7} value={keyId} onChange={(value) => setKeyId(typeof value === 'number' ? value : 0)} />
            </label>
          }
        />
      ) : null}
      {mode === 'vod' ? (
        <VodPlayer
          key={String(jitter)}
          jitter={jitter}
          onState={onState}
          params={
            <Space>
              <Text>注入到达抖动</Text>
              <Switch checked={jitter} onChange={setJitter} />
            </Space>
          }
        />
      ) : null}
    </Space>
  )
}
