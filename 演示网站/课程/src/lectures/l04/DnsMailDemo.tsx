import { useEffect, useState, type ReactNode } from 'react'
import { Segmented, Space, Switch, Timeline, Tree, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { buildDnsScene, buildMailScene, type DnsMode, type Lecture04Mode, type MailMode } from './dnsScene'

const { Text } = Typography

function Node({
  x,
  y,
  title,
  status,
}: {
  x: number
  y: number
  title: string
  status: string
}) {
  return (
    <g>
      <rect x={x - 68} y={y - 30} width={136} height={60} rx={8} fill="#fff" stroke="#135200" strokeWidth={2} />
      <text x={x} y={y - 6} textAnchor="middle" fontSize={14} fontWeight={700} fill="#135200">
        {title}
      </text>
      <text x={x} y={y + 14} textAnchor="middle" fontSize={11} fill="#333">
        {status}
      </text>
    </g>
  )
}

function DnsPlayer({
  mode,
  cacheOn,
  cached,
  onResolved,
  onState,
  params,
}: {
  mode: DnsMode
  cacheOn: boolean
  cached: boolean
  onResolved: () => void
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildDnsScene(mode, cacheOn, cached, 0)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildDnsScene(mode, cacheOn, cached, player.timeMs)

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  useEffect(() => {
    if (scene.stateId === 'l04-iterative-done' || scene.stateId === 'l04-recursive-done') onResolved()
  }, [onResolved, scene.stateId])

  return (
    <PlayerShell
      title="域名解析：递归、迭代与缓存"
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
          <svg viewBox="0 0 720 320" width={720} height={320} role="img" aria-label="DNS 查询动画">
            <rect width={720} height={320} fill="#f6ffed" />
            <line x1={78} y1={220} x2={250} y2={220} stroke="#95de64" strokeWidth={3} />
            <line x1={250} y1={220} x2={400} y2={70} stroke="#95de64" strokeWidth={3} />
            <line x1={250} y1={220} x2={530} y2={150} stroke="#95de64" strokeWidth={3} />
            <line x1={250} y1={220} x2={650} y2={250} stroke="#95de64" strokeWidth={3} />
            <line x1={400} y1={70} x2={530} y2={150} stroke="#d9f7be" strokeWidth={2} />
            <line x1={530} y1={150} x2={650} y2={250} stroke="#d9f7be" strokeWidth={2} />
            <Node x={78} y={220} title="主机" status={scene.host} />
            <Node x={250} y={220} title="本地 DNS" status={scene.local} />
            <Node x={400} y={70} title="根服务器" status={scene.root} />
            <Node x={530} y={150} title="顶级域" status={scene.tld} />
            <Node x={650} y={250} title="权威服务器" status={scene.auth} />
            {scene.packets.map((packet) => (
              <g key={packet.id} transform={`translate(${packet.x}, ${packet.y})`}>
                <rect x={-78} y={-13} width={156} height={26} rx={6} fill="#fff566" stroke="#333" />
                <text textAnchor="middle" y={5} fontSize={12}>
                  {packet.label}
                </text>
              </g>
            ))}
            {scene.cacheLeftMs !== null ? (
              <text x={16} y={300} fontSize={14}>
                缓存计时剩余 {(scene.cacheLeftMs / 1000).toFixed(1)} 秒（示意，课件典型值为 48 小时）
              </text>
            ) : null}
          </svg>
        </div>
      }
    />
  )
}

function MailPlayer({
  mode,
  onState,
  params,
}: {
  mode: MailMode
  onState: (id: string) => void
  params: ReactNode
}) {
  const preview = buildMailScene(mode, 0)
  const player = useTimelinePlayer(preview.durationMs, 200)
  const scene = buildMailScene(mode, player.timeMs)

  useEffect(() => {
    onState(scene.stateId)
  }, [onState, scene.stateId])

  return (
    <PlayerShell
      title="电子邮件：SMTP 投递，再按 POP3 或 IMAP 收取"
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
          <svg viewBox="0 0 720 280" width={720} height={280} role="img" aria-label="邮件投递与收取动画">
            <rect width={720} height={280} fill="#fff7e6" />
            <line x1={80} y1={160} x2={640} y2={160} stroke="#ffc069" strokeWidth={4} />
            <Node x={80} y={160} title="Alice 代理" status={scene.aliceUa} />
            <Node x={250} y={160} title="Alice 服务器" status={scene.aliceSrv} />
            <Node x={470} y={160} title="Bob 服务器" status={scene.bobSrv} />
            <Node x={640} y={160} title="Bob 代理" status={scene.bobUa} />
            {scene.packets.map((packet) => (
              <g key={packet.id} transform={`translate(${packet.x}, ${packet.y - 36})`}>
                <rect x={-70} y={-13} width={140} height={26} rx={6} fill="#ffd591" stroke="#333" />
                <text textAnchor="middle" y={5} fontSize={12}>
                  {packet.label}
                </text>
              </g>
            ))}
            <text x={16} y={260} fontSize={14}>
              邮箱：{scene.mailbox}
            </text>
          </svg>
          <Timeline
            style={{ marginTop: 8 }}
            items={scene.events.slice(-4).map((event) => ({ content: event.text }))}
          />
        </div>
      }
    />
  )
}

export function DnsMailDemo({ onState }: { onState: (id: string) => void }) {
  const [kind, setKind] = useState<Lecture04Mode>('dns')
  const [dnsMode, setDnsMode] = useState<DnsMode>('iterative')
  const [cacheOn, setCacheOn] = useState(false)
  const [cached, setCached] = useState(false)
  const [mailMode, setMailMode] = useState<MailMode>('smtp')

  const dnsParams = (
    <Space orientation="vertical" size="small">
      <Segmented
        value={dnsMode}
        options={[
          { label: '迭代（默认）', value: 'iterative' },
          { label: '递归', value: 'recursive' },
        ]}
        onChange={(value) => setDnsMode(value as DnsMode)}
      />
      <Space>
        <Text>使用缓存</Text>
        <Switch
          checked={cacheOn}
          onChange={(checked) => {
            setCacheOn(checked)
          }}
        />
        <Text type="secondary">{cached ? '本地已有上次结果' : '先完整解析一次再打开缓存'}</Text>
      </Space>
    </Space>
  )

  return (
    <Space orientation="vertical" size="middle" style={{ width: '100%' }}>
      <Segmented
        value={kind}
        options={[
          { label: 'DNS 解析', value: 'dns' },
          { label: '电子邮件', value: 'mail' },
        ]}
        onChange={(value) => setKind(value as Lecture04Mode)}
      />
      <Tree
        defaultExpandAll
        selectable={false}
        treeData={[
          {
            title: '根',
            key: 'root',
            children: [
              {
                title: '.com 顶级域',
                key: 'com',
                children: [{ title: 'abc.com 权威区：y.abc.com', key: 'abc' }],
              },
            ],
          },
        ]}
      />
      {kind === 'dns' ? (
        <DnsPlayer
          key={`${dnsMode}-${cacheOn && cached}`}
          mode={dnsMode}
          cacheOn={cacheOn}
          cached={cached}
          onResolved={() => setCached(true)}
          onState={onState}
          params={dnsParams}
        />
      ) : (
        <MailPlayer
          key={mailMode}
          mode={mailMode}
          onState={onState}
          params={
            <Segmented
              value={mailMode}
              options={[
                { label: '只看 SMTP', value: 'smtp' },
                { label: 'SMTP + POP3', value: 'pop3' },
                { label: 'SMTP + IMAP', value: 'imap' },
              ]}
              onChange={(value) => setMailMode(value as MailMode)}
            />
          }
        />
      )}
    </Space>
  )
}
