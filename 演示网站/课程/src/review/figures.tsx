import { FigureFrame } from './ReviewChrome'

function Node({
  x,
  y,
  label,
}: {
  x: number
  y: number
  label: string
}) {
  return (
    <g>
      <circle cx={x} cy={y} r="24" fill="#fff" stroke="#0f3d68" strokeWidth="2.5" />
      <text x={x} y={y + 6} textAnchor="middle" fontSize="18" fill="#0f3d68" fontWeight="700">
        {label}
      </text>
    </g>
  )
}

function Cost({ x, y, value }: { x: number; y: number; value: string }) {
  return (
    <text x={x} y={y} textAnchor="middle" fontSize="16" fill="#ad4e00" fontWeight="700">
      {value}
    </text>
  )
}

export function DistanceVectorFigure() {
  return (
    <FigureFrame
      title="第四题拓扑（按试卷图重绘）"
      note="结点与链路代价来自 2022 考题第 2 页插图。文字抽取不含该图，本页按图中标注重画，没有另补代价。"
    >
      <svg viewBox="0 0 760 300" role="img" aria-label="距离向量拓扑：A 连 B 与 E，B 连 C，C 连 D，D 连 E，E 连 F">
        <rect width="760" height="300" fill="#f8fbfe" />
        <line x1="94" y1="78" x2="246" y2="78" stroke="#0f3d68" strokeWidth="3" />
        <line x1="294" y1="78" x2="446" y2="78" stroke="#0f3d68" strokeWidth="3" />
        <line x1="88" y1="98" x2="252" y2="198" stroke="#0f3d68" strokeWidth="3" />
        <line x1="470" y1="102" x2="470" y2="196" stroke="#0f3d68" strokeWidth="3" />
        <line x1="94" y1="220" x2="246" y2="220" stroke="#0f3d68" strokeWidth="3" />
        <line x1="294" y1="220" x2="446" y2="220" stroke="#0f3d68" strokeWidth="3" />
        <Node x={70} y={78} label="A" />
        <Node x={270} y={78} label="B" />
        <Node x={470} y={78} label="C" />
        <Node x={470} y={220} label="D" />
        <Node x={270} y={220} label="E" />
        <Node x={70} y={220} label="F" />
        <Cost x={180} y={64} value="2" />
        <Cost x={370} y={64} value="7" />
        <Cost x={168} y={140} value="5" />
        <Cost x={496} y={156} value="2" />
        <Cost x={170} y={208} value="4" />
        <Cost x={370} y={208} value="6" />
      </svg>
    </FigureFrame>
  )
}

function Addr({
  x,
  y,
  lines,
  anchor = 'start',
}: {
  x: number
  y: number
  lines: string[]
  anchor?: 'start' | 'middle'
}) {
  return (
    <text x={x} y={y} fontSize="15" fill="#1f1f1f" textAnchor={anchor}>
      {lines.map((line, index) => (
        <tspan key={line} x={x} dy={index === 0 ? 0 : 18}>
          {line}
        </tspan>
      ))}
    </text>
  )
}

export function WirelessAccessFigure() {
  return (
    <FigureFrame
      title="第六题网络（按试卷图重绘）"
      note="地址来自 2022 考题第 3 页插图。无线主机在题干第（3）问才被指定为 192.168.1.6/29、00:00:00:00:00:06，图上没有事先画出这两个值。窄屏可在框内左右滑动查看全部地址。"
    >
      <svg viewBox="0 0 1140 580" role="img" aria-label="无线主机经接入点、交换机和网关到达目的主机，交换机还连接 DHCP 服务器">
        <rect width="1140" height="580" fill="#f8fbfe" />

        <text x="40" y="42" fontSize="16" fill="#0f3d68" fontWeight="700">
          无线主机
        </text>
        <rect x="40" y="54" width="92" height="58" rx="4" fill="#d6e4f0" stroke="#0f3d68" />
        <line x1="132" y1="84" x2="250" y2="168" stroke="#0f3d68" strokeWidth="2" strokeDasharray="7 5" />
        <text x="168" y="78" fontSize="15" fill="#595959">
          无线链路
        </text>

        <text x="236" y="148" fontSize="16" fill="#0f3d68" fontWeight="700">
          WiFi AP
        </text>
        <rect x="250" y="158" width="100" height="54" rx="4" fill="#e6f4ff" stroke="#0f3d68" />
        <Addr x={188} y={236} lines={['无线侧', '192.168.1.5/29', '00:00:00:00:00:05']} />
        <Addr x={368} y={236} lines={['有线侧', '192.168.1.4/29', '00:00:00:00:00:04']} />

        <line x1="350" y1="185" x2="530" y2="185" stroke="#0f3d68" strokeWidth="2.5" />
        <rect x="530" y="158" width="110" height="54" rx="4" fill="#fff7e6" stroke="#ad6800" />
        <text x="552" y="192" fontSize="16" fill="#874d00" fontWeight="700">
          交换机
        </text>
        <Addr x={500} y={236} lines={['192.168.1.3/29', '00:00:00:00:00:03']} />

        <line x1="585" y1="158" x2="585" y2="96" stroke="#0f3d68" strokeWidth="2.5" />
        <rect x="530" y="36" width="110" height="60" rx="4" fill="#f6ffed" stroke="#389e0d" />
        <text x="548" y="72" fontSize="16" fill="#237804" fontWeight="700">
          DHCP
        </text>
        <Addr x={656} y={48} lines={['DHCP 服务器', '192.168.1.7/29', '00:00:00:00:00:07']} />

        <line x1="640" y1="185" x2="820" y2="300" stroke="#0f3d68" strokeWidth="2.5" />
        <Addr x={700} y={148} lines={['朝向网关', '192.168.1.2/29', '00:00:00:00:00:02']} />

        <rect x="820" y="286" width="128" height="58" rx="16" fill="#f9f0ff" stroke="#531dab" />
        <text x="836" y="322" fontSize="16" fill="#531dab" fontWeight="700">
          网关路由器
        </text>
        <Addr x={640} y={360} lines={['左侧接口', '192.168.1.1/29', '00:00:00:00:00:01']} />
        <Addr x={960} y={298} lines={['右侧接口', '192.168.1.9/29', '00:00:00:00:00:09']} />

        <line x1="884" y1="344" x2="910" y2="430" stroke="#0f3d68" strokeWidth="2.5" />
        <rect x="860" y="430" width="100" height="54" rx="4" fill="#fff1f0" stroke="#a8071a" />
        <text x="874" y="464" fontSize="16" fill="#a8071a" fontWeight="700">
          目的主机
        </text>
        <Addr x={720} y={500} lines={['192.168.1.10/29', '00:00:00:00:00:10']} />
      </svg>
    </FigureFrame>
  )
}

export function BottleneckFigure() {
  return (
    <FigureFrame
      title="第七题拓扑（按试卷图重绘）"
      note="图中只给出带宽、延迟和队列的符号。试卷写明 B2 远小于 B1 与 B3，没有给出具体数值，本页不补数字。"
    >
      <svg viewBox="0 0 900 230" role="img" aria-label="主机 A 经两台交换机到达主机 B，三段链路的带宽和延迟分别为 B1 D1、B2 D2、B3 D3">
        <rect width="900" height="230" fill="#f8fbfe" />
        <rect x="28" y="84" width="78" height="64" rx="4" fill="#e6f4ff" stroke="#0f3d68" />
        <text x="46" y="122" fontSize="16" fill="#0f3d68" fontWeight="700">
          主机 A
        </text>
        <line x1="106" y1="116" x2="250" y2="116" stroke="#0f3d68" strokeWidth="3" />
        <text x="128" y="78" fontSize="15" fill="#1f1f1f">
          带宽: B1 bps
        </text>
        <text x="128" y="100" fontSize="15" fill="#1f1f1f">
          延迟: D1 s
        </text>
        <rect x="250" y="84" width="92" height="64" rx="4" fill="#fff7e6" stroke="#ad6800" />
        <text x="266" y="122" fontSize="16" fill="#874d00" fontWeight="700">
          交换机
        </text>
        <text x="236" y="172" fontSize="15" fill="#1f1f1f">
          队列大小: Q1 bits
        </text>
        <line x1="342" y1="116" x2="530" y2="116" stroke="#0f3d68" strokeWidth="3" />
        <text x="378" y="78" fontSize="15" fill="#1f1f1f">
          带宽: B2 bps
        </text>
        <text x="378" y="100" fontSize="15" fill="#1f1f1f">
          延迟: D2 s
        </text>
        <rect x="530" y="84" width="92" height="64" rx="4" fill="#fff7e6" stroke="#ad6800" />
        <text x="546" y="122" fontSize="16" fill="#874d00" fontWeight="700">
          交换机
        </text>
        <text x="516" y="172" fontSize="15" fill="#1f1f1f">
          队列大小: Q2 bits
        </text>
        <line x1="622" y1="116" x2="780" y2="116" stroke="#0f3d68" strokeWidth="3" />
        <text x="648" y="78" fontSize="15" fill="#1f1f1f">
          带宽: B3 bps
        </text>
        <text x="648" y="100" fontSize="15" fill="#1f1f1f">
          延迟: D3 s
        </text>
        <rect x="780" y="84" width="78" height="64" rx="4" fill="#e6f4ff" stroke="#0f3d68" />
        <text x="798" y="122" fontSize="16" fill="#0f3d68" fontWeight="700">
          主机 B
        </text>
      </svg>
    </FigureFrame>
  )
}
