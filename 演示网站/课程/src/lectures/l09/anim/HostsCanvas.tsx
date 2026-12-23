import type { FlightView } from './motion'

interface HostsCanvasProps {
  leftTitle: string
  rightTitle: string
  leftState: string
  rightState: string
  leftNote: string
  rightNote: string
  packets: FlightView[]
  timerText: string | null
  timerRatio: number | null
  footer: string
}

export function HostsCanvas({
  leftTitle,
  rightTitle,
  leftState,
  rightState,
  leftNote,
  rightNote,
  packets,
  timerText,
  timerRatio,
  footer,
}: HostsCanvasProps) {
  return (
    <svg viewBox="0 0 720 340" role="img" aria-label="主机之间的报文动画">
      <rect x="16" y="24" width="150" height="150" rx="10" fill="#e6f4ff" stroke="#1677ff" />
      <rect x="554" y="24" width="150" height="150" rx="10" fill="#f6ffed" stroke="#389e0d" />
      <text className="lecture-svg-label" x="91" y="52" textAnchor="middle" fontWeight="700">
        {leftTitle}
      </text>
      <text className="lecture-svg-label" x="629" y="52" textAnchor="middle" fontWeight="700">
        {rightTitle}
      </text>
      <text className="lecture-svg-label" x="91" y="84" textAnchor="middle">
        {leftState}
      </text>
      <text className="lecture-svg-label" x="629" y="84" textAnchor="middle">
        {rightState}
      </text>
      <text className="lecture-svg-small" x="91" y="114" textAnchor="middle">
        {leftNote}
      </text>
      <text className="lecture-svg-small" x="629" y="114" textAnchor="middle">
        {rightNote}
      </text>
      <line x1="166" y1="100" x2="554" y2="100" stroke="#91caff" strokeWidth="3" />
      <line x1="166" y1="150" x2="554" y2="150" stroke="#b7eb8f" strokeWidth="3" />
      <text className="lecture-svg-small" x="360" y="92" textAnchor="middle">
        去程
      </text>
      <text className="lecture-svg-small" x="360" y="168" textAnchor="middle">
        回程
      </text>
      {packets
        .filter((packet) => packet.visible)
        .map((packet) => (
          <g key={packet.id} data-packet-id={packet.id} data-packet-x={packet.x.toFixed(2)}>
            <rect
              x={packet.x - 78}
              y={packet.y}
              width="156"
              height="28"
              rx="6"
              fill={packet.lost ? '#fff1f0' : '#fff7e6'}
              stroke={packet.lost ? '#cf1322' : '#d48806'}
            />
            <text className="lecture-svg-small" x={packet.x} y={packet.y + 19} textAnchor="middle">
              {packet.label}
            </text>
          </g>
        ))}
      {timerText && timerRatio !== null ? (
        <g>
          <text className="lecture-svg-label" x="24" y="214">
            {timerText}
          </text>
          <rect x="24" y="224" width="280" height="16" rx="4" fill="#f0f0f0" stroke="#8c8c8c" />
          <rect x="24" y="224" width={280 * Math.min(1, timerRatio)} height="16" rx="4" fill="#fa8c16" />
        </g>
      ) : null}
      <text className="lecture-svg-label" x="24" y="280">
        {footer}
      </text>
    </svg>
  )
}
