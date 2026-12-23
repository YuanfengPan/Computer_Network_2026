import { useEffect, useState, type ReactNode } from 'react'
import { Segmented, Space, Switch, Timeline, Tree, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import {
  buildDnsScene,
  buildMailScene,
  DNS_NODE_BOX,
  DNS_NODES,
  DNS_PACKET,
  MAIL_NODE_BOX,
  MAIL_NODES,
  MAIL_PACKET,
  type DnsMode,
  type Lecture04Mode,
  type MailMode,
} from './dnsScene'
import { wrapSvgLabel } from './motion'

const { Text } = Typography

function Node({
  x,
  y,
  title,
  status,
  halfW = DNS_NODE_BOX.halfW,
  halfH = DNS_NODE_BOX.halfH,
}: {
  x: number
  y: number
  title: string
  status: string
  halfW?: number
  halfH?: number
}) {
  const lines = wrapSvgLabel(status, halfW * 2 - 12, 11)
  return (
    <g>
      <rect x={x - halfW} y={y - halfH} width={halfW * 2} height={halfH * 2} rx={8} fill="#fff" stroke="#135200" strokeWidth={2} />
      <text x={x} y={y - 8} textAnchor="middle" fontSize={14} fontWeight={700} fill="#135200">
        {title}
      </text>
      {lines.slice(0, 2).map((line, index) => (
        <text key={`${line}-${index}`} x={x} y={y + 12 + index * 13} textAnchor="middle" fontSize={11} fill="#333">
          {line}
        </text>
      ))}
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
            <line x1={DNS_NODES.host.x} y1={DNS_NODES.host.y} x2={DNS_NODES.local.x} y2={DNS_NODES.local.y} stroke="#95de64" strokeWidth={3} />
            <line x1={DNS_NODES.local.x} y1={DNS_NODES.local.y} x2={DNS_NODES.root.x} y2={DNS_NODES.root.y} stroke="#95de64" strokeWidth={3} />
            <line x1={DNS_NODES.local.x} y1={DNS_NODES.local.y} x2={DNS_NODES.tld.x} y2={DNS_NODES.tld.y} stroke="#95de64" strokeWidth={3} />
            <line x1={DNS_NODES.local.x} y1={DNS_NODES.local.y} x2={DNS_NODES.auth.x} y2={DNS_NODES.auth.y} stroke="#95de64" strokeWidth={3} />
            <line x1={DNS_NODES.root.x} y1={DNS_NODES.root.y} x2={DNS_NODES.tld.x} y2={DNS_NODES.tld.y} stroke="#d9f7be" strokeWidth={2} />
            <line x1={DNS_NODES.tld.x} y1={DNS_NODES.tld.y} x2={DNS_NODES.auth.x} y2={DNS_NODES.auth.y} stroke="#d9f7be" strokeWidth={2} />
            <Node x={DNS_NODES.host.x} y={DNS_NODES.host.y} title="主机" status={scene.host} />
            <Node x={DNS_NODES.local.x} y={DNS_NODES.local.y} title="本地 DNS" status={scene.local} />
            <Node x={DNS_NODES.root.x} y={DNS_NODES.root.y} title="根服务器" status={scene.root} />
            <Node x={DNS_NODES.tld.x} y={DNS_NODES.tld.y} title="顶级域" status={scene.tld} />
            <Node x={DNS_NODES.auth.x} y={DNS_NODES.auth.y} title="权威服务器" status={scene.auth} />
            {scene.packets.map((packet) => (
              <g key={packet.id} transform={`translate(${packet.x}, ${packet.y})`}>
                <rect x={-DNS_PACKET.halfW} y={-DNS_PACKET.halfH} width={DNS_PACKET.halfW * 2} height={DNS_PACKET.halfH * 2} rx={6} fill="#fff566" stroke="#333" />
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
            <line x1={MAIL_NODES.aliceUa.x} y1={MAIL_NODES.aliceUa.y} x2={MAIL_NODES.bobUa.x} y2={MAIL_NODES.bobUa.y} stroke="#ffc069" strokeWidth={4} />
            <Node x={MAIL_NODES.aliceUa.x} y={MAIL_NODES.aliceUa.y} title="Alice 代理" status={scene.aliceUa} halfW={MAIL_NODE_BOX.halfW} halfH={MAIL_NODE_BOX.halfH} />
            <Node x={MAIL_NODES.aliceSrv.x} y={MAIL_NODES.aliceSrv.y} title="Alice 服务器" status={scene.aliceSrv} halfW={MAIL_NODE_BOX.halfW} halfH={MAIL_NODE_BOX.halfH} />
            <Node x={MAIL_NODES.bobSrv.x} y={MAIL_NODES.bobSrv.y} title="Bob 服务器" status={scene.bobSrv} halfW={MAIL_NODE_BOX.halfW} halfH={MAIL_NODE_BOX.halfH} />
            <Node x={MAIL_NODES.bobUa.x} y={MAIL_NODES.bobUa.y} title="Bob 代理" status={scene.bobUa} halfW={MAIL_NODE_BOX.halfW} halfH={MAIL_NODE_BOX.halfH} />
            {scene.packets.map((packet) => (
              <g key={packet.id} transform={`translate(${packet.x}, ${packet.y})`}>
                <rect x={-MAIL_PACKET.halfW} y={-MAIL_PACKET.halfH} width={MAIL_PACKET.halfW * 2} height={MAIL_PACKET.halfH * 2} rx={6} fill="#ffd591" stroke="#333" />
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
