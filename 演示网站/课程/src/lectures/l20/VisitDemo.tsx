import { useEffect } from 'react'
import { Segmented, Typography } from 'antd'
import { PlayerShell, useTimelinePlayer } from '../../shared'
import { VISIT_LAYOUT, visitDuration, visitView, type VisitScenario } from './visitModel'

const { Text } = Typography

export function VisitDemo({
  scenario,
  onScenario,
  onState,
}: {
  scenario: VisitScenario
  onScenario: (scenario: VisitScenario) => void
  onState: (stateId: string) => void
}) {
  const durationMs = visitDuration(scenario)
  const player = useTimelinePlayer(durationMs, 350)
  const view = visitView(player.timeMs, scenario)

  useEffect(() => {
    onState(view.stateId)
  }, [onState, view.stateId])

  useEffect(() => {
    player.reset()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scenario, durationMs])

  const { HOST, SWITCH, ROUTER } = VISIT_LAYOUT

  return (
    <PlayerShell
      title="一次上网：DHCP、ARP、DNS、TCP、HTTP"
      caption={view.caption}
      playing={player.playing}
      canStep
      timeMs={player.timeMs}
      durationMs={durationMs}
      events={view.events.map((item) => ({ id: item.id, text: item.text }))}
      onPlay={player.play}
      onPause={player.pause}
      onStep={player.step}
      onReset={player.reset}
      canvas={
        <svg
          viewBox="0 0 960 680"
          width={960}
          height={680}
          role="img"
          aria-label="综合上网过程动画"
          data-demo-state={view.stateId}
          data-time-ms={Math.round(player.timeMs)}
        >
          <rect x="0" y="0" width="960" height="640" fill="#f7fbff" />
          <text x="20" y="28" fontSize="16" fontWeight="700" fill="#0f3d68">
            校园网 68.80.2.0/24
          </text>
          <text x="430" y="28" fontSize="16" fontWeight="700" fill="#0f3d68">
            运营商 68.80.0.0/13
          </text>
          <text x="760" y="28" fontSize="16" fontWeight="700" fill="#0f3d68">
            Google 64.233.160.0/19
          </text>

          <line x1={HOST.x} y1="300" x2={HOST.x} y2={HOST.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1={SWITCH.x} y1="300" x2={SWITCH.x} y2={SWITCH.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1={ROUTER.x} y1="300" x2={ROUTER.x} y2={ROUTER.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1={HOST.x} y1={HOST.y} x2={ROUTER.x} y2={ROUTER.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1={ROUTER.x} y1="198" x2={ROUTER.x} y2={ROUTER.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1={ROUTER.x} y1={ROUTER.y} x2="700" y2={ROUTER.y} stroke="#8aa4bb" strokeWidth="3" />
          <line x1="700" y1={ROUTER.y} x2="700" y2="278" stroke="#8aa4bb" strokeWidth="3" />
          <line x1="700" y1="278" x2="742" y2="239" stroke="#8aa4bb" strokeWidth="3" />
          <line x1="700" y1="278" x2="742" y2="120" stroke="#8aa4bb" strokeWidth="3" />

          <rect x="20" y="48" width="200" height="188" rx="10" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
          <text x="120" y="72" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            笔记本
          </text>
          {view.hostLines.map((line, index) => (
            <text key={line} x="32" y={96 + index * 16} fontSize="13" fill="#1f1f1f">
              {line}
            </text>
          ))}

          <rect x="250" y="70" width="160" height="100" rx="10" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
          <text x="330" y="94" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            交换机
          </text>
          {view.switchLines.map((line, index) => (
            <text key={line} x="262" y={118 + index * 16} fontSize="13" fill="#1f1f1f">
              {line}
            </text>
          ))}

          <rect x="450" y="48" width="180" height="150" rx="10" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
          <text x="540" y="72" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            路由器
          </text>
          {view.routerLines.map((line, index) => (
            <text key={line} x="462" y={96 + index * 18} fontSize="13" fill="#1f1f1f">
              {line}
            </text>
          ))}

          <rect x="742" y="48" width="196" height="72" rx="10" fill="#fff" stroke="#0f3d68" strokeWidth="2" />
          <text x="840" y="76" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            DNS 服务器
          </text>
          <text x="840" y="100" textAnchor="middle" fontSize="13" fill="#1f1f1f">
            68.80.0.53
          </text>

          <rect x="742" y="200" width="196" height="78" rx="10" fill={view.pageShown ? '#f6ffed' : '#fff'} stroke="#0f3d68" strokeWidth="2" />
          <text x="840" y="228" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0f3d68">
            Web 服务器
          </text>
          <text x="840" y="252" textAnchor="middle" fontSize="13" fill="#1f1f1f">
            64.233.169.105
          </text>

          {view.packets.map((packet) => (
            <g key={packet.id} data-packet-id={packet.id} data-packet-x={packet.x.toFixed(2)}>
              <rect
                x={packet.x - 92}
                y={packet.y - 22}
                width="184"
                height="40"
                rx="6"
                fill={packet.lost ? '#fff1f0' : '#fff7e6'}
                stroke={packet.lost ? '#cf1322' : '#0f3d68'}
              />
              <text x={packet.x} y={packet.y - 4} textAnchor="middle" fontSize="13" fontWeight="700" fill="#1f1f1f">
                {packet.label}
              </text>
              <text x={packet.x} y={packet.y + 12} textAnchor="middle" fontSize="11" fill="#434343">
                {packet.detail}
              </text>
            </g>
          ))}

          <rect x="20" y="430" width="300" height="130" rx="8" fill="#fff" stroke="#91a8bf" />
          <text x="32" y="452" fontSize="15" fontWeight="700" fill="#0f3d68">
            当前封装
          </text>
          {view.stackLines.map((line, index) => (
            <text key={`${line}-${index}`} x="32" y={474 + index * 18} fontSize="13" fill="#1f1f1f">
              {line}
            </text>
          ))}

          <rect x="336" y="430" width="300" height="130" rx="8" fill="#fff" stroke="#91a8bf" />
          <text x="348" y="452" fontSize="15" fontWeight="700" fill="#0f3d68">
            当前步骤
          </text>
          <text x="348" y="476" fontSize="15" fill="#1f1f1f">
            {view.phase}
          </text>
          <text x="348" y="500" fontSize="14" fill="#1f1f1f">
            {view.clockLabel}
          </text>
          <text x="348" y="522" fontSize="13" fill="#434343">
            状态 {view.stateId}
          </text>
          <text x="348" y="544" fontSize="13" fill="#434343">
            {view.pageShown ? '浏览器：页面已显示' : '浏览器：尚未显示页面'}
          </text>

          <rect x="652" y="430" width="288" height="130" rx="8" fill="#fff" stroke="#91a8bf" />
          <text x="664" y="452" fontSize="15" fontWeight="700" fill="#0f3d68">
            地址怎么变
          </text>
          <text x="664" y="476" fontSize="13" fill="#1f1f1f">
            广播帧目的 MAC：FF-FF-FF-FF-FF-FF
          </text>
          <text x="664" y="498" fontSize="13" fill="#1f1f1f">
            出校园网后 IP 目的保持最终主机
          </text>
          <text x="664" y="520" fontSize="13" fill="#1f1f1f">
            路由器只解到 IP，下一跳改写 MAC
          </text>
          <text x="664" y="542" fontSize="13" fill="#1f1f1f">
            演示地址用于把课件步骤画清楚
          </text>

          <text x="20" y="586" fontSize="14" fill="#1f1f1f">
            {view.clockLabel} · 暂停后分组和时钟都停在当前时刻
          </text>
          <text x="20" y="610" fontSize="13" fill="#434343">
            窄屏请左右滑动。分组走在设备下方的通道上，不覆盖路由器文字。名称和主机状态保持可读。
          </text>
          <text x="20" y="632" fontSize="13" fill="#434343">
            颜色不是唯一标记：丢失分组带 ×，已显示页面会写出“页面已显示”。
          </text>
        </svg>
      }
      params={
        <div className="l20-controls">
          <Text>过程</Text>
          <Segmented
            value={scenario}
            options={[
              { label: '完整五步', value: 'full' },
              { label: 'ARP 回复丢失', value: 'arp-drop' },
              { label: '已缓存网关 MAC', value: 'arp-cached' },
            ]}
            onChange={(value) => onScenario(value as VisitScenario)}
          />
        </div>
      }
    />
  )
}
