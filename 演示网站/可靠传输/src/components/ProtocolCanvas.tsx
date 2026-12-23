import type { Flight, Scene, SeqCell } from '@/engine/types'

const TONE: Record<SeqCell['tone'], string> = {
  idle: '#efe8da',
  sent: '#f3d7a1',
  acked: '#c9dfc8',
  window: '#c5daf0',
  recv: '#c9dfc8',
  buffer: '#f0d2b0',
  expected: '#f6c7c2',
}

function packetColor(flight: Flight) {
  if (flight.lost) return '#b42318'
  if (flight.corrupt) return '#b45309'
  if (flight.kind === 'ack') return '#1f7a4d'
  if (flight.kind === 'nak') return '#b42318'
  return '#1f4e79'
}

export function ProtocolCanvas({ scene, flights }: { scene: Scene; flights: Flight[] }) {
  return (
    <div className="overflow-hidden rounded-xl border bg-[#fbf8f2]">
      <svg viewBox="0 0 760 360" className="h-auto min-h-[240px] w-full" role="img" aria-label="可靠传输协议动画">
        <defs>
          <linearGradient id="channel" x1="0" x2="1">
            <stop offset="0%" stopColor="#d7e4f0" />
            <stop offset="50%" stopColor="#efe4cf" />
            <stop offset="100%" stopColor="#d7e4f0" />
          </linearGradient>
        </defs>
        <rect x="0" y="0" width="760" height="360" fill="#fbf8f2" />
        <rect x="168" y="78" width="424" height="168" rx="18" fill="url(#channel)" opacity="0.9" />
        <text x="380" y="102" textAnchor="middle" fill="#5c6570" fontSize="13">
          {scene.channel}
        </text>
        <path d="M188 150 H572" stroke="#9bb0c4" strokeDasharray="6 6" />
        <path d="M188 214 H572" stroke="#9bb0c4" strokeDasharray="6 6" />
        <text x="380" y="142" textAnchor="middle" fill="#7b8794" fontSize="11">
          数据方向 →
        </text>
        <text x="380" y="236" textAnchor="middle" fill="#7b8794" fontSize="11">
          ← 确认方向
        </text>

        <HostBox x={28} title={scene.sender.name} role={scene.sender.role} status={scene.sender.status} lines={scene.sender.lines} timer={scene.sender.timer} />
        <HostBox x={592} title={scene.receiver.name} role={scene.receiver.role} status={scene.receiver.status} lines={scene.receiver.lines} timer={scene.receiver.timer} />

        {flights.map((flight) => {
          const goingRight = flight.from === 'sender'
          const x0 = goingRight ? 168 : 592
          const x1 = goingRight ? 592 : 168
          const y = flight.kind === 'data' ? 150 : 214
          const x = x0 + (x1 - x0) * flight.progress
          const fade = flight.lost && flight.progress >= 0.5 ? 0.15 : 1
          return (
            <g key={flight.id} opacity={fade}>
              <rect x={x - 34} y={y - 16} width="68" height="28" rx="8" fill={packetColor(flight)} />
              <text x={x} y={y + 4} textAnchor="middle" fill="#fff" fontSize="11" fontWeight="600">
                {flight.label}
              </text>
              {flight.lost && flight.progress >= 0.5 ? (
                <text x={x} y={y - 22} textAnchor="middle" fill="#b42318" fontSize="16" fontWeight="700">
                  × 丢失
                </text>
              ) : null}
              {flight.corrupt ? (
                <text x={x} y={y - 22} textAnchor="middle" fill="#b45309" fontSize="11">
                  校验失败
                </text>
              ) : null}
              {flight.delayed ? (
                <text x={x} y={y + 28} textAnchor="middle" fill="#8a5a12" fontSize="11">
                  延迟
                </text>
              ) : null}
            </g>
          )
        })}

        {scene.seq ? (
          <g>
            {scene.seq.map((cell, index) => {
              const x = 70 + index * 62
              return (
                <g key={`${cell.value}-${index}`}>
                  <rect x={x} y="292" width="50" height="32" rx="6" fill={TONE[cell.tone]} stroke="#cfc6b6" />
                  <text x={x + 25} y="313" textAnchor="middle" fill="#1c2430" fontSize="13" fontWeight="600">
                    {cell.value}
                  </text>
                </g>
              )
            })}
          </g>
        ) : (
          <text x="380" y="318" textAnchor="middle" fill="#5c6570" fontSize="13">
            {scene.note ?? scene.caption}
          </text>
        )}
      </svg>
    </div>
  )
}

function HostBox({
  x,
  title,
  role,
  status,
  lines,
  timer,
}: {
  x: number
  title: string
  role: string
  status: string
  lines: string[]
  timer?: { label: string; ratio: number } | null
}) {
  return (
    <g>
      <rect x={x} y="48" width="140" height="230" rx="16" fill="#fff" stroke="#d9d1c3" />
      <text x={x + 70} y="74" textAnchor="middle" fill="#1f4e79" fontSize="15" fontWeight="700">
        {title}
      </text>
      <text x={x + 70} y="94" textAnchor="middle" fill="#5c6570" fontSize="11">
        {role}
      </text>
      <rect x={x + 12} y="106" width="116" height="24" rx="8" fill="#e7eef5" />
      <text x={x + 70} y="122" textAnchor="middle" fill="#1f4e79" fontSize="11">
        {status}
      </text>
      {lines.slice(0, 5).map((line, index) => (
        <text key={line + index} x={x + 14} y={148 + index * 18} fill="#1c2430" fontSize="11">
          {line}
        </text>
      ))}
      {timer ? (
        <g>
          <rect x={x + 14} y="246" width="112" height="8" rx="4" fill="#ece7dc" />
          <rect x={x + 14} y="246" width={112 * Math.max(0, Math.min(1, timer.ratio))} height="8" rx="4" fill="#c47b2b" />
          <text x={x + 70} y="270" textAnchor="middle" fill="#8a5a12" fontSize="10">
            {timer.label}
          </text>
        </g>
      ) : null}
    </g>
  )
}
