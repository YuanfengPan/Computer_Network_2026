import { useEffect, useMemo, useState } from 'react'
import { Segmented, Switch, Table, Tag } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { eventsUpTo, lerp, segment } from './motion'

type Scene = 'frag' | 'dhcp' | 'arp' | 'nat' | 'trace'

const DURATIONS: Record<Scene, number> = {
  frag: 12000,
  dhcp: 14000,
  arp: 12000,
  nat: 14000,
  trace: 16000,
}

function Packet({
  x,
  y,
  label,
  sub,
  fill = '#d6e8ff',
}: {
  x: number
  y: number
  label: string
  sub: string
  fill?: string
}) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect width="132" height="48" rx="6" fill={fill} stroke="#0f3d68" />
      <text x="8" y="20" fontSize="14" fontWeight="700">
        {label}
      </text>
      <text x="8" y="38" fontSize="13">
        {sub}
      </text>
    </g>
  )
}

export function ProtocolDemo({ onState }: { onState: (state: string) => void }) {
  const [scene, setScene] = useState<Scene>('dhcp')
  const [dropOffer, setDropOffer] = useState(false)
  const player = useTimelinePlayer(DURATIONS[scene], 250)
  const timeMs = player.timeMs

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scene, dropOffer])

  const stateId = useMemo(() => {
    if (scene === 'dhcp') {
      if (dropOffer && timeMs >= 5000) return 'l13-dhcp-offer-lost'
      if (timeMs >= 12000) return 'l13-dhcp-ack'
      if (timeMs >= 8000) return 'l13-dhcp-request'
      if (timeMs >= 4000) return 'l13-dhcp-offer'
      return 'l13-dhcp-discover'
    }
    if (scene === 'arp') {
      if (timeMs >= 9000) return 'l13-arp-cached'
      if (timeMs >= 5000) return 'l13-arp-reply'
      return 'l13-arp-query'
    }
    if (scene === 'nat') {
      if (timeMs >= 11000) return 'l13-nat-return'
      if (timeMs >= 5000) return 'l13-nat-mapped'
      return 'l13-nat-out'
    }
    if (scene === 'frag') {
      if (timeMs >= 10000) return 'l13-frag-reassembled'
      if (timeMs >= 4500) return 'l13-frag-split'
      return 'l13-frag-start'
    }
    if (timeMs >= 13000) return 'l13-trace-done'
    if (timeMs >= 5400) return 'l13-trace-hop2'
    return 'l13-trace-hop1'
  }, [dropOffer, scene, timeMs])

  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const caption = (() => {
    if (scene === 'dhcp') {
      if (dropOffer && timeMs >= 5200) return 'DHCP Offer 在途中丢失。客户收不到地址，事务停在等待提供报文，地址表仍为空。'
      if (dropOffer && timeMs >= 3200) return 'DHCP 服务器发出 Offer，该报文正在途中，尚未到达客户。'
      if (timeMs < 3200) return '新主机从 UDP 68 广播 DHCP Discover。源 IP 为 0.0.0.0，目的 IP 为 255.255.255.255。'
      if (timeMs < 6800) return 'DHCP 服务器 223.1.2.5 发出 Offer，提议地址 223.1.2.4，并带上默认路由器、DNS 和掩码。'
      if (timeMs < 10400) return '客户广播 DHCP Request，声明接受 223.1.2.4。'
      if (timeMs < 12000) return '服务器发出 DHCP ACK，地址 223.1.2.4 正在送往客户。'
      return '服务器发出 DHCP ACK。客户地址表现在写入 223.1.2.4。'
    }
    if (scene === 'arp') {
      if (timeMs < 4200) return '主机 A 209.0.0.5 的 ARP 表没有 B 的映射，于是广播 ARP 请求。'
      if (timeMs < 8600) return '局域网上的主机都收到请求。只有 209.0.0.6 单播回复自己的 MAC 08-00-2B-00-EE-0A。'
      return 'A 把 B 的 IP 与 MAC 写入 ARP 表，随后可直接封装数据帧。'
    }
    if (scene === 'nat') {
      if (timeMs < 4200) return '内网主机发出数据报，源为 10.0.0.1:3345，目的为 128.119.40.186:80。'
      if (timeMs < 8200) return 'NAT 把源改写为 138.76.29.7:5001，并写入转换表。'
      if (timeMs < 11200) return '返回数据报正在送回 NAT，目的仍是 138.76.29.7:5001。'
      return '返回数据报的目的已改回 10.0.0.1:3345，内网主机收到响应。'
    }
    if (scene === 'frag') {
      if (timeMs < 3600) return '原始数据报数据部分 3800 字节，标识相同，准备按链路 MTU 分片。'
      if (timeMs < 10000) return '分成三片：偏移 0、175、350。前两片 MF=1，最后一片 MF=0。'
      return '三片到达目的端，按标识和片偏移重组。IPv4 只在目的端重组。'
    }
    if (timeMs < 3600) return '源正在发送 TTL=1 的 UDP 探测。第一跳稍后会把 TTL 减到 0。'
    if (timeMs < 5400) return '第一跳路由器把 TTL 减到 0，丢弃探测，并返回 ICMP 超时。'
    if (timeMs < 8600) return '源正在发送 TTL=2 的探测。第二跳稍后处理这次探测。'
    if (timeMs < 10400) return '第二跳返回 ICMP 超时，源由此知道第二跳地址。'
    if (timeMs < 13000) return '源正在发送 TTL=3 的探测，探测尚未得到目的主机的回复。'
    return '目的主机返回 ICMP 端口不可达，Traceroute 停止。同一跳课件会探测 3 次，这里画出第 1 次。'
  })()

  const events = (() => {
    if (scene === 'dhcp') {
      const items = [
        { at: 400, id: 'd1', text: '客户广播 DHCP Discover，事务 ID 654' },
        { at: 3200, id: 'd2', text: dropOffer ? '服务器发出 Offer' : '服务器 Offer：yiaddr 223.1.2.4' },
        { at: dropOffer ? 5200 : 6800, id: 'd3', text: dropOffer ? 'Offer 丢失，客户未获得地址' : '客户广播 DHCP Request，事务 ID 655' },
        { at: dropOffer ? 5200 : 10400, id: 'd4', text: dropOffer ? '地址表仍为空' : '服务器发出 DHCP ACK' },
        { at: 12000, id: 'd5', text: '客户写入地址 223.1.2.4' },
      ]
      return eventsUpTo(timeMs, dropOffer ? items.slice(0, 4) : items)
    }
    if (scene === 'arp') {
      return eventsUpTo(timeMs, [
        { at: 400, id: 'a1', text: 'A 广播 ARP 请求：谁是 209.0.0.6' },
        { at: 4200, id: 'a2', text: 'B 单播 ARP 响应，带上自己的 MAC' },
        { at: 8600, id: 'a3', text: 'A 的 ARP 表新增 209.0.0.6 的映射' },
      ])
    }
    if (scene === 'nat') {
      return eventsUpTo(timeMs, [
        { at: 400, id: 'n1', text: '内网发出 10.0.0.1:3345 → 128.119.40.186:80' },
        { at: 4200, id: 'n2', text: 'NAT 表新增 138.76.29.7:5001 ↔ 10.0.0.1:3345' },
        { at: 8200, id: 'n3', text: '返回分组到达 NAT，开始按表改回内网地址' },
        { at: 11200, id: 'n4', text: '返回数据报的目的已改回 10.0.0.1:3345' },
      ])
    }
    if (scene === 'frag') {
      return eventsUpTo(timeMs, [
        { at: 400, id: 'f1', text: '原始数据报 3800 字节进入较小 MTU 的链路' },
        { at: 3600, id: 'f2', text: '生成三片，标识相同，偏移 0 / 175 / 350' },
        { at: 10000, id: 'f3', text: '目的端收齐三片并重组' },
      ])
    }
    return eventsUpTo(timeMs, [
      { at: 400, id: 't1', text: '发出 TTL=1 探测' },
      { at: 3600, id: 't2', text: '第 1 跳返回 ICMP 超时' },
      { at: 5400, id: 't3', text: '发出 TTL=2 探测' },
      { at: 8600, id: 't4', text: '第 2 跳返回 ICMP 超时' },
      { at: 10400, id: 't5', text: '发出 TTL=3 探测' },
      { at: 13000, id: 't6', text: '目的返回端口不可达' },
    ])
  })()

  const dhcpRows =
    scene === 'dhcp' && !dropOffer && timeMs >= 12000
      ? [{ key: '1', item: 'IP 地址', value: '223.1.2.4' }, { key: '2', item: '默认路由器', value: '223.1.2.1' }, { key: '3', item: 'DNS', value: '课件同时给出 DNS 与掩码' }]
      : [{ key: '0', item: 'IP 地址', value: '尚未获得' }]

  const arpRows =
    scene === 'arp' && timeMs >= 9000
      ? [{ key: 'b', ip: '209.0.0.6', mac: '08-00-2B-00-EE-0A' }]
      : [{ key: 'empty', ip: '—', mac: '表为空' }]

  const natRows =
    scene === 'nat' && timeMs >= 5000
      ? [{ key: 'm', wan: '138.76.29.7, 5001', lan: '10.0.0.1, 3345' }]
      : [{ key: 'empty', wan: '—', lan: '尚无表项' }]

  return (
    <PlayerShell
      title="分片、DHCP、ARP、NAT 与 Traceroute"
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
              { label: 'DHCP', value: 'dhcp' },
              { label: 'ARP', value: 'arp' },
              { label: 'NAT', value: 'nat' },
              { label: '分片', value: 'frag' },
              { label: 'Traceroute', value: 'trace' },
            ]}
          />
          {scene === 'dhcp' ? (
            <Switch checked={dropOffer} onChange={setDropOffer} checkedChildren="丢失 Offer" unCheckedChildren="Offer 正常到达" />
          ) : null}
        </div>
      }
      events={events}
      canvas={
        <div>
          <svg viewBox="0 0 720 400" width={720} height={400} role="img" aria-label="网络层协议过程" data-demo-state={stateId}>
            <rect x="8" y="8" width="704" height="384" rx="10" fill="#fffaf3" stroke="#d7c4a3" />
            {scene === 'dhcp' ? (
              <>
                <rect x="28" y="70" width="150" height="70" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="44" y="100" fontSize="16" fontWeight="700">客户主机</text>
                <text x="44" y="122" fontSize="14">UDP 68</text>
                <rect x="520" y="70" width="170" height="70" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="536" y="100" fontSize="16" fontWeight="700">DHCP 服务器</text>
                <text x="536" y="122" fontSize="14">223.1.2.5 : 67</text>
                {timeMs < 3200 ? <Packet x={lerp(190, 500, segment(timeMs, 400, 3000))} y={80} label="Discover" sub="广播 255.255.255.255" fill="#ffe8b0" /> : null}
                {!dropOffer && timeMs >= 3200 && timeMs < 6800 ? (
                  <Packet x={lerp(500, 190, segment(timeMs, 3400, 6400))} y={150} label="Offer" sub="yiaddr 223.1.2.4" fill="#d9f2d0" />
                ) : null}
                {dropOffer && timeMs >= 3200 && timeMs < 5600 ? (
                  <Packet x={lerp(500, 340, segment(timeMs, 3400, 5200))} y={150} label="Offer" sub="中途丢失" fill="#f4c7c3" />
                ) : null}
                {dropOffer && timeMs >= 5200 ? (
                  <text x="250" y="250" fontSize="16" fontWeight="700" fill="#8a1c1c">
                    Offer 已丢失，客户仍未获得地址
                  </text>
                ) : null}
                {!dropOffer && timeMs >= 6800 && timeMs < 10400 ? (
                  <Packet x={lerp(190, 500, segment(timeMs, 7000, 10000))} y={80} label="Request" sub="接受 223.1.2.4" fill="#ffe8b0" />
                ) : null}
                {!dropOffer && timeMs >= 10400 ? (
                  <Packet x={lerp(500, 190, segment(timeMs, 10600, 13200))} y={150} label="ACK" sub="223.1.2.4" fill="#d9f2d0" />
                ) : null}
                {!dropOffer && timeMs >= 12000 ? (
                  <text x="250" y="250" fontSize="16" fontWeight="700" fill="#0f3d68">
                    客户地址已写入 223.1.2.4
                  </text>
                ) : null}
              </>
            ) : null}

            {scene === 'arp' ? (
              <>
                {[
                  { x: 40, name: 'A', ip: '209.0.0.5' },
                  { x: 220, name: 'X', ip: '其他主机' },
                  { x: 400, name: 'B', ip: '209.0.0.6' },
                  { x: 560, name: 'Y', ip: '其他主机' },
                ].map((host) => (
                  <g key={host.name}>
                    <rect x={host.x} y="60" width="120" height="64" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={host.x + 12} y="86" fontSize="16" fontWeight="700">主机 {host.name}</text>
                    <text x={host.x + 12} y="108" fontSize="13">{host.ip}</text>
                  </g>
                ))}
                {timeMs < 4200
                  ? [220, 400, 560].map((x, index) => (
                      <Packet
                        key={x}
                        x={lerp(50, x, segment(timeMs, 400 + index * 200, 3800))}
                        y={140 + index * 58}
                        label="ARP 请求"
                        sub="广播查询 B"
                        fill="#ffe8b0"
                      />
                    ))
                  : null}
                {timeMs >= 4200 && timeMs < 8600 ? (
                  <Packet x={lerp(400, 50, segment(timeMs, 4400, 8200))} y={220} label="ARP 响应" sub="MAC 见下方" fill="#d9f2d0" />
                ) : null}
                {timeMs >= 8600 ? (
                  <g>
                    <rect x="40" y="200" width="420" height="88" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x="56" y="228" fontSize="15" fontWeight="700">A 的 ARP 表</text>
                    <text x="56" y="254" fontSize="14">209.0.0.6 → 08-00-2B-00-EE-0A</text>
                    <text x="56" y="276" fontSize="13">随后可按该 MAC 直接封装数据帧</text>
                  </g>
                ) : null}
              </>
            ) : null}

            {scene === 'nat' ? (
              <>
                <rect x="24" y="70" width="150" height="80" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="36" y="100" fontSize="16" fontWeight="700">主机 10.0.0.1</text>
                <text x="36" y="124" fontSize="14">端口 3345</text>
                <rect x="270" y="70" width="170" height="80" rx="8" fill="#fff7e6" stroke="#c47b00" strokeWidth="2" />
                <text x="286" y="100" fontSize="16" fontWeight="700">NAT</text>
                <text x="286" y="124" fontSize="14">138.76.29.7</text>
                <rect x="530" y="70" width="160" height="80" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="544" y="100" fontSize="16" fontWeight="700">服务器</text>
                <text x="544" y="124" fontSize="14">128.119.40.186:80</text>
                {timeMs < 4200 ? (
                  <Packet x={lerp(180, 270, segment(timeMs, 300, 3800))} y={180} label="出站" sub="源 10.0.0.1:3345" />
                ) : null}
                {timeMs >= 4200 && timeMs < 8200 ? (
                  <Packet x={lerp(440, 530, segment(timeMs, 4400, 7800))} y={180} label="出站改写" sub="源 138.76.29.7:5001" fill="#ffe8b0" />
                ) : null}
                {timeMs >= 5000 ? (
                  <text x="180" y="330" fontSize="15" fontWeight="700">转换表：138.76.29.7:5001 ↔ 10.0.0.1:3345</text>
                ) : null}
                {timeMs >= 8200 && timeMs < 11200 ? (
                  <Packet x={lerp(530, 440, segment(timeMs, 8400, 10800))} y={250} label="返回" sub="目的 :5001" fill="#d9f2d0" />
                ) : null}
                {timeMs >= 11200 ? (
                  <Packet x={lerp(270, 180, segment(timeMs, 11400, 13600))} y={250} label="还原" sub="目的 10.0.0.1:3345" fill="#d9f2d0" />
                ) : null}
              </>
            ) : null}

            {scene === 'frag' ? (
              <>
                <rect x="24" y="50" width="150" height="64" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="40" y="88" fontSize="16" fontWeight="700">源或路由器</text>
                <rect x="540" y="50" width="150" height="64" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x="560" y="82" fontSize="16" fontWeight="700">目的端重组</text>
                <text x="556" y="102" fontSize="13">{timeMs >= 10000 ? '已重组 3800 字节' : '等待各片到达'}</text>
                {timeMs < 3600 ? <Packet x={lerp(180, 300, segment(timeMs, 200, 3200))} y={140} label="原始数据报" sub="数据 3800 字节" /> : null}
                {timeMs >= 3600
                  ? [0, 1, 2].map((index) => {
                      const offsets = ['偏移 0 MF=1', '偏移 175 MF=1', '偏移 350 MF=0']
                      const progress = segment(timeMs, 3800 + index * 400, 9000 + index * 200)
                      return (
                        <Packet
                          key={offsets[index]}
                          x={lerp(250, 520, progress)}
                          y={130 + index * 62}
                          label={`片 ${index + 1}`}
                          sub={offsets[index] ?? ''}
                          fill="#ffe8b0"
                        />
                      )
                    })
                  : null}
              </>
            ) : null}

            {scene === 'trace' ? (
              <>
                {[
                  { x: 24, name: '源主机' },
                  { x: 200, name: '路由器 1' },
                  { x: 376, name: '路由器 2' },
                  { x: 552, name: '目的主机' },
                ].map((node) => (
                  <g key={node.name}>
                    <rect x={node.x} y="56" width="140" height="58" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                    <text x={node.x + 16} y="90" fontSize="16" fontWeight="700">{node.name}</text>
                  </g>
                ))}
                {timeMs < 3600 ? <Packet x={lerp(160, 210, segment(timeMs, 200, 3000))} y={150} label="UDP 探测" sub={`TTL ${timeMs < 3000 ? 1 : 0}`} /> : null}
                {timeMs >= 3600 && timeMs < 5400 ? <Packet x={lerp(210, 40, segment(timeMs, 3700, 5200))} y={220} label="ICMP 超时" sub="源=路由器 1" fill="#f4c7c3" /> : null}
                {timeMs >= 5400 && timeMs < 8600 ? <Packet x={lerp(40, 390, segment(timeMs, 5600, 8200))} y={150} label="UDP 探测" sub="TTL 2→1→0" /> : null}
                {timeMs >= 8600 && timeMs < 10400 ? <Packet x={lerp(390, 40, segment(timeMs, 8700, 10200))} y={220} label="ICMP 超时" sub="源=路由器 2" fill="#f4c7c3" /> : null}
                {timeMs >= 10400 && timeMs < 13000 ? <Packet x={lerp(40, 560, segment(timeMs, 10600, 12600))} y={150} label="UDP 探测" sub="TTL=3" /> : null}
                {timeMs >= 13000 ? <Packet x={lerp(560, 40, segment(timeMs, 13200, 15600))} y={250} label="端口不可达" sub="目的主机返回" fill="#d9f2d0" /> : null}
              </>
            ) : null}
          </svg>
          <div style={{ marginTop: 8 }}>
            {scene === 'dhcp' ? (
              <>
                <Tag>客户获得的配置随 ACK 写入</Tag>
                <Table size="small" pagination={false} dataSource={dhcpRows} columns={[{ title: '项目', dataIndex: 'item' }, { title: '当前值', dataIndex: 'value' }]} />
              </>
            ) : null}
            {scene === 'arp' ? (
              <>
                <Tag>ARP 表随响应写入</Tag>
                <Table size="small" pagination={false} dataSource={arpRows} columns={[{ title: 'IP', dataIndex: 'ip' }, { title: 'MAC', dataIndex: 'mac' }]} />
              </>
            ) : null}
            {scene === 'nat' ? (
              <>
                <Tag>NAT 转换表随出站连接写入</Tag>
                <Table size="small" pagination={false} dataSource={natRows} columns={[{ title: '广域网地址及端口', dataIndex: 'wan' }, { title: '局域网地址及端口', dataIndex: 'lan' }]} />
              </>
            ) : null}
          </div>
        </div>
      }
    />
  )
}
