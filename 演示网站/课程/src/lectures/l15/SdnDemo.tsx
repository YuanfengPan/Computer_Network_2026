import { useEffect, useMemo, useState } from 'react'
import { Radio, Switch, Table, Tag } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { eventsUpTo, lerp, segment } from './motion'

export function SdnDemo({ onState }: { onState: (state: string) => void }) {
  const [traditional, setTraditional] = useState(false)
  const [failLink, setFailLink] = useState(false)
  const durationMs = traditional ? 12000 : failLink ? 18000 : 14000
  const player = useTimelinePlayer(durationMs, 250)
  const timeMs = player.timeMs

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [traditional, failLink, durationMs])

  const stateId = useMemo(() => {
    if (traditional) return timeMs >= 9000 ? 'l15-traditional-done' : 'l15-traditional'
    if (failLink) {
      if (timeMs >= 15000) return 'l15-rerouted'
      if (timeMs >= 9000) return 'l15-link-failed'
      if (timeMs >= 5000) return 'l15-installed'
      if (timeMs >= 2500) return 'l15-packet-in'
      return 'l15-idle'
    }
    if (timeMs >= 11000) return 'l15-forwarded'
    if (timeMs >= 6000) return 'l15-installed'
    if (timeMs >= 2500) return 'l15-packet-in'
    return 'l15-idle'
  }, [failLink, timeMs, traditional])

  useEffect(() => {
    onState(stateId)
  }, [onState, stateId])

  const installed = !traditional && timeMs >= (failLink ? 5000 : 6000)
  const rerouted = failLink && timeMs >= 13000
  const flowRows = traditional
    ? [{ key: 't', match: '各路由器本地计算', action: '按自己的转发表转发' }]
    : !installed
      ? [{ key: 'empty', match: '（空）', action: '无匹配则 Packet-in' }]
      : rerouted
        ? [{ key: 'r', match: 'IP Dst = 51.6.0.8', action: 'forward(3) 改走备用链路' }]
        : [{ key: 'f', match: 'IP Dst = 51.6.0.8', action: 'forward(6)' }]

  const caption = traditional
    ? timeMs < 6000
      ? '传统方式下，每台路由器运行自己的路由算法，邻居之间接力传播可达信息。'
      : '各路由器分别算出转发表。没有中心控制器下发流表，路径由分布式计算决定。'
    : failLink
      ? timeMs < 5000
        ? '新流到达时交换机没有匹配项，通过 Packet-in 交给控制器，控制器写入 forward(6)。'
        : timeMs < 9000
          ? '后续分组按已安装流表从端口 6 转发。'
          : timeMs < 13000
            ? '链路故障，交换机用端口状态消息通知控制器。控制器更新拓扑并重算路径。'
            : '控制器修改流表。目的 51.6.0.8 改为从端口 3 发出，后续分组改走新路径。'
      : timeMs < 2500
        ? '主机发出目的 IP 为 51.6.0.8 的分组，交换机流表此时为空。'
        : timeMs < 6000
          ? '匹配失败，交换机把分组 Packet-in 给控制器。'
          : timeMs < 10000
            ? '控制器计算后下发流表：目的 IP 51.6.0.8 转发到端口 6。'
            : '后续同类分组直接匹配流表，从端口 6 转发，不必再次询问控制器。'

  const events = traditional
    ? eventsUpTo(timeMs, [
        { at: 400, id: 't1', text: '路由器 R1 向邻居发送自己的路由信息' },
        { at: 4000, id: 't2', text: 'R2、R3 各自更新本地路由表' },
        { at: 8000, id: 't3', text: '各路由器独立形成转发表' },
      ])
    : eventsUpTo(timeMs, [
        { at: 400, id: 's1', text: '分组到达交换机，流表无匹配' },
        { at: 2800, id: 's2', text: 'Packet-in：分组送往控制器' },
        { at: 6200, id: 's3', text: failLink ? '控制器安装 forward(6)' : '控制器安装：51.6.0.8 → 端口 6' },
        { at: 10000, id: 's4', text: failLink ? '端口状态上报链路故障' : '后续分组按流表从端口 6 发出' },
        { at: 14000, id: 's5', text: failLink ? '控制器改写流表，路径改变' : '转发完成' },
      ])

  const packetInUntil = failLink ? 5000 : 6000
  const pktX = traditional
    ? lerp(40, 560, segment(timeMs, 500, 10000))
    : timeMs < 2800
      ? lerp(30, 180, segment(timeMs, 200, 2400))
      : timeMs < packetInUntil
        ? lerp(180, 286, segment(timeMs, 2800, 4200))
        : lerp(300, rerouted ? 400 : 560, segment(timeMs, failLink ? 14000 : 10000, failLink ? 17000 : 13000))
  const pktY = !traditional && timeMs >= 2800 && timeMs < packetInUntil ? lerp(236, 92, segment(timeMs, 2800, 4200)) : rerouted ? 300 : 236

  return (
    <PlayerShell
      title="流表匹配、控制器下发与路径改变"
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
            value={traditional ? 'trad' : 'sdn'}
            onChange={(event) => setTraditional(event.target.value === 'trad')}
            optionType="button"
            options={[
              { label: 'SDN 控制器下发', value: 'sdn' },
              { label: '传统路由器各自计算', value: 'trad' },
            ]}
          />
          <Switch
            checked={failLink}
            disabled={traditional}
            onChange={setFailLink}
            checkedChildren="随后链路故障"
            unCheckedChildren="链路正常"
          />
        </div>
      }
      events={events}
      canvas={
        <div>
          <svg viewBox="0 0 720 380" width={720} height={380} role="img" aria-label="软件定义网络转发" data-demo-state={stateId}>
            <rect x="8" y="8" width="704" height="360" rx="10" fill="#f6f4fb" stroke="#c5bdd8" />
            {!traditional ? (
              <>
                <rect x="250" y="24" width="220" height="58" rx="8" fill="#fff" stroke="#5b3d91" strokeWidth="2" />
                <text x="268" y="50" fontSize="16" fontWeight="700">SDN 控制器</text>
                <text x="268" y="70" fontSize="13">南向接口 OpenFlow</text>
              </>
            ) : (
              <text x="24" y="40" fontSize="15">传统控制平面：邻居之间交换路由信息</text>
            )}
            <rect x="24" y="150" width="120" height="64" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
            <text x="40" y="188" fontSize="16" fontWeight="700">主机</text>
            {[
              { x: 200, name: traditional ? 'R1' : '交换机 S1' },
              { x: 380, name: traditional ? 'R2' : '交换机 S2' },
              { x: 560, name: traditional ? 'R3' : '端口 6 主机' },
            ].map((node) => (
              <g key={node.name}>
                <rect x={node.x} y="150" width="140" height="64" rx="8" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
                <text x={node.x + 12} y="188" fontSize="15" fontWeight="700">{node.name}</text>
              </g>
            ))}
            {!traditional && installed ? (
              <text x="24" y="300" fontSize="15" fontWeight="700" fill="#0f3d68">
                {rerouted ? '流表动作 forward(3)' : '流表动作 forward(6)'}
              </text>
            ) : null}
            {failLink && timeMs >= 9000 ? (
              <text x="250" y="356" fontSize="15" fontWeight="700" fill="#8a1c1c">原端口 6 链路故障</text>
            ) : null}
            {rerouted ? (
              <>
                <rect x="540" y="286" width="150" height="58" rx="8" fill="#fff7e6" stroke="#c47b00" strokeWidth="2" />
                <text x="556" y="320" fontSize="15" fontWeight="700">改走端口 3</text>
              </>
            ) : null}
            {!traditional && timeMs >= 2800 && timeMs < packetInUntil ? (
              <text x="40" y="118" fontSize="15" fontWeight="700" fill="#5b3d91">Packet-in</text>
            ) : null}
            <g transform={`translate(${pktX} ${pktY})`}>
              <rect width="124" height="44" rx="6" fill="#d6e8ff" stroke="#0f3d68" />
              <text x="8" y="18" fontSize="14" fontWeight="700">分组</text>
              <text x="8" y="36" fontSize="13">dst 51.6.0.8</text>
            </g>
            {traditional && timeMs > 1000 && timeMs < 7000 ? (
              <g transform={`translate(${lerp(220, 400, segment(timeMs, 1000, 6500))} 100)`}>
                <rect width="110" height="36" rx="6" fill="#ffe8b0" stroke="#0f3d68" />
                <text x="8" y="23" fontSize="14">路由更新</text>
              </g>
            ) : null}
          </svg>
          <div style={{ marginTop: 8 }}>
            <Tag>{traditional ? '传统转发表由各路由器自己形成' : '流表项由控制器写入，并可随故障改写'}</Tag>
            <Table
              size="small"
              pagination={false}
              dataSource={flowRows}
              columns={[
                { title: '匹配', dataIndex: 'match' },
                { title: '动作', dataIndex: 'action' },
              ]}
            />
          </div>
        </div>
      }
    />
  )
}
