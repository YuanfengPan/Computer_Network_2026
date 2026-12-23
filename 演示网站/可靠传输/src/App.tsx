import { useMemo, useState } from 'react'
import { Menu } from 'lucide-react'

import { DemoPlayer } from '@/components/DemoPlayer'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { lecture } from '@/data/lecture'
import { useDemoPlayer } from '@/engine/useDemoPlayer'
import { PipelinePage } from '@/pages/PipelinePage'
import { createChannelSim, type ChannelCase } from '@/sims/channel'
import { createGbnSim } from '@/sims/gbn'
import { createRdt10Sim } from '@/sims/rdt10'
import { createRdt30Sim } from '@/sims/rdt30'
import { createSrSim } from '@/sims/sr'
import { createStopWaitSim } from '@/sims/stopwait'
import { createTcpByteSim, createTcpFastSim } from '@/sims/tcp'

export default function App() {
  const [page, setPage] = useState('overview')
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <div className="mx-auto flex min-h-svh max-w-7xl flex-col lg:flex-row">
      <aside className="hidden w-64 shrink-0 border-r bg-card/70 p-5 lg:block">
        <Nav page={page} onChange={setPage} />
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between gap-3 border-b bg-card/80 px-4 py-3 lg:px-8">
          <div>
            <div className="text-muted-foreground text-xs">{lecture.course}</div>
            <h1 className="text-lg font-semibold">{lecture.title}</h1>
          </div>
          <div className="flex items-center gap-2">
            <Dialog>
              <DialogTrigger asChild>
                <Button variant="outline" size="sm">
                  课件对应
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>演示与课件的对应关系</DialogTitle>
                  <DialogDescription>
                    内容依据《第三讲_传输层(2)可靠传输》。动画用来观察分组、确认、超时和窗口，不替代课件中的状态机细节。
                  </DialogDescription>
                </DialogHeader>
                <ul className="space-y-2 text-sm leading-6">
                  <li>不可靠信道：出错、丢包、乱序</li>
                  <li>rdt 1.0 到 rdt 3.0：停等、序号、超时</li>
                  <li>流水线、回退 N、选择重传</li>
                  <li>TCP 字节序号、捎带、快速重传</li>
                </ul>
              </DialogContent>
            </Dialog>
            <Sheet open={menuOpen} onOpenChange={setMenuOpen}>
              <SheetTrigger asChild>
                <Button variant="outline" size="icon" className="lg:hidden">
                  <Menu />
                </Button>
              </SheetTrigger>
              <SheetContent>
                <SheetHeader>
                  <SheetTitle>目录</SheetTitle>
                </SheetHeader>
                <Nav
                  page={page}
                  onChange={(id) => {
                    setPage(id)
                    setMenuOpen(false)
                  }}
                />
              </SheetContent>
            </Sheet>
          </div>
        </header>
        <main className="flex-1 space-y-4 px-4 py-5 lg:px-8">
          {page === 'overview' ? <Overview onOpen={setPage} /> : null}
          {page === 'channel' ? <ChannelDemo /> : null}
          {page === 'rdt10' ? <Rdt10Demo /> : null}
          {page === 'rdt20' ? <StopWaitDemo mode="rdt20" /> : null}
          {page === 'seq' ? <SeqDemo /> : null}
          {page === 'rdt30' ? <Rdt30Demo /> : null}
          {page === 'pipeline' ? <PipelinePage /> : null}
          {page === 'gbn' ? <GbnDemo /> : null}
          {page === 'sr' ? <SrDemo /> : null}
          {page === 'tcp' ? <TcpDemo /> : null}
        </main>
      </div>
    </div>
  )
}

function Nav({ page, onChange }: { page: string; onChange: (id: string) => void }) {
  return (
    <nav className="space-y-1">
      <div className="mb-4">
        <div className="text-primary text-sm font-semibold">可靠传输演示</div>
        <p className="text-muted-foreground mt-1 text-xs leading-5">第三讲动画课件</p>
      </div>
      {lecture.outline.map((item) => (
        <button
          key={item.id}
          type="button"
          onClick={() => onChange(item.id)}
          className={`block w-full rounded-md px-3 py-2 text-left text-sm ${page === item.id ? 'bg-primary text-primary-foreground' : 'hover:bg-accent'}`}
        >
          {item.label}
        </button>
      ))}
    </nav>
  )
}

function Overview({ onOpen }: { onOpen: (id: string) => void }) {
  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <Badge className="w-fit">授课教师 {lecture.teacher}</Badge>
          <CardTitle className="text-2xl">{lecture.title}</CardTitle>
          <CardDescription className="text-base leading-7">{lecture.overview}</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-2">
          {lecture.goals.map((goal) => (
            <div key={goal} className="rounded-lg border bg-muted/40 px-3 py-2 text-sm">
              {goal}
            </div>
          ))}
        </CardContent>
      </Card>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {lecture.outline
          .filter((item) => item.id !== 'overview')
          .map((item) => (
            <button key={item.id} type="button" onClick={() => onOpen(item.id)} className="text-left">
              <Card className="h-full hover:border-primary/40">
                <CardHeader>
                  <CardTitle className="text-base">{item.label}</CardTitle>
                  <CardDescription>打开对应动画或交互计算</CardDescription>
                </CardHeader>
              </Card>
            </button>
          ))}
      </div>
    </div>
  )
}

function ChannelDemo() {
  const [kind, setKind] = useState<ChannelCase>('corrupt')
  const factory = useMemo(() => () => createChannelSim(kind), [kind])
  const player = useDemoPlayer(factory, kind)
  return (
    <div className="space-y-4">
      <Tabs value={kind} onValueChange={(value) => setKind(value as ChannelCase)}>
        <TabsList>
          <TabsTrigger value="ok">正常到达</TabsTrigger>
          <TabsTrigger value="corrupt">比特差错</TabsTrigger>
          <TabsTrigger value="loss">丢包</TabsTrigger>
          <TabsTrigger value="reorder">乱序</TabsTrigger>
        </TabsList>
      </Tabs>
      <DemoPlayer
        title="不可靠信道"
        description="可靠传输要保证数据完整、正确、有序地从源到达目的。本讲假设错误可被校验发现，但不讨论恶意篡改。"
        player={player}
      />
    </div>
  )
}

function Rdt10Demo() {
  const factory = useMemo(() => () => createRdt10Sim(), [])
  const player = useDemoPlayer(factory, 'rdt10')
  return (
    <DemoPlayer
      title="完美信道：rdt 1.0"
      description="乌托邦协议假设报文不会丢失或受损。发送方封装后直接交给下层，接收方解封装后交给上层。"
      player={player}
    />
  )
}

function StopWaitDemo({ mode }: { mode: 'rdt20' | 'rdt21' | 'rdt22' }) {
  const factory = useMemo(() => () => createStopWaitSim(mode), [mode])
  const player = useDemoPlayer(factory, mode)
  const copy = {
    rdt20: {
      title: '停等式：rdt 2.0',
      description: 'ARQ 三要素是差错检测、反馈和重传。rdt 2.0 用哑帧 ACK/NAK；发出一个分组后停下来等待。',
    },
    rdt21: {
      title: '序号：rdt 2.1',
      description: '若 ACK/NAK 出错，发送方直接重传。分组带 1 bit 序号，接收方丢弃重复分组。',
    },
    rdt22: {
      title: '无 NAK：rdt 2.2',
      description: 'ACK 带上最近正确接收的序号。确认出错或序号不符时，发送方重传。',
    },
  }[mode]
  return (
    <DemoPlayer
      title={copy.title}
      description={copy.description}
      player={player}
      injectCorrupt
      injectAckLoss={mode !== 'rdt20'}
    />
  )
}

function SeqDemo() {
  const [mode, setMode] = useState<'rdt21' | 'rdt22'>('rdt21')
  return (
    <div className="space-y-4">
      <Tabs value={mode} onValueChange={(value) => setMode(value as 'rdt21' | 'rdt22')}>
        <TabsList>
          <TabsTrigger value="rdt21">rdt 2.1 序号</TabsTrigger>
          <TabsTrigger value="rdt22">rdt 2.2 取消 NAK</TabsTrigger>
        </TabsList>
      </Tabs>
      <StopWaitDemo mode={mode} />
    </div>
  )
}

function Rdt30Demo() {
  const factory = useMemo(() => () => createRdt30Sim(), [])
  const player = useDemoPlayer(factory, 'rdt30')
  return (
    <DemoPlayer
      title="rdt 3.0：超时与重传"
      description="分组或确认可能丢失，确认也可能延迟。接收方状态机与 rdt 2.2 相同，差别在发送方增加计时器。可注入丢失、出错或延迟后再播放。"
      player={player}
      injectPacketLoss
      injectAckLoss
      injectDelay
      injectCorrupt
    />
  )
}

function GbnDemo() {
  const [lose, setLose] = useState('2')
  const factory = useMemo(() => () => createGbnSim(4, lose === 'none' ? null : Number(lose)), [lose])
  const player = useDemoPlayer(factory, `gbn-${lose}`)
  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>选择要丢失的分组</CardTitle>
          <CardDescription>默认重现课件例子：窗口 N=4，pkt2 丢失。GBN 接收方丢弃失序分组，发送方超时后回退重传。</CardDescription>
        </CardHeader>
        <CardContent className="max-w-xs space-y-2">
          <Label>丢失分组</Label>
          <Select value={lose} onValueChange={setLose}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="none">不丢失</SelectItem>
              <SelectItem value="2">丢失 pkt2</SelectItem>
              <SelectItem value="1">丢失 pkt1</SelectItem>
            </SelectContent>
          </Select>
        </CardContent>
      </Card>
      <DemoPlayer
        title="回退 N"
        description="发送方保存未确认分组，只用一个计时器对准最早未确认分组。累积确认向前推进窗口。"
        player={player}
      />
    </div>
  )
}

function SrDemo() {
  const [lose, setLose] = useState('2')
  const [loseAck, setLoseAck] = useState('none')
  const factory = useMemo(
    () => () => createSrSim(4, lose === 'none' ? null : Number(lose), loseAck === 'none' ? null : Number(loseAck)),
    [lose, loseAck],
  )
  const player = useDemoPlayer(factory, `sr-${lose}-${loseAck}`)
  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>注入丢失</CardTitle>
          <CardDescription>默认对应课件：pkt2 丢失后，pkt3 被缓存。也可让某个 ACK 丢失，观察接收方为何仍要确认旧分组。</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-2">
            <Label>丢失分组</Label>
            <Select value={lose} onValueChange={setLose}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="none">不丢失</SelectItem>
                <SelectItem value="2">丢失 pkt2</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <Label>丢失确认</Label>
            <Select value={loseAck} onValueChange={setLoseAck}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="none">确认不丢失</SelectItem>
                <SelectItem value="1">丢失 ACK 1</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>
      <DemoPlayer
        title="选择重传"
        description="每个分组单独确认、单独计时。窗口大小不能超过序号空间的一半，否则重传分组可能被当成新分组。"
        player={player}
      />
    </div>
  )
}

function TcpDemo() {
  const [mode, setMode] = useState('byte')
  const factory = useMemo(() => () => (mode === 'byte' ? createTcpByteSim() : createTcpFastSim()), [mode])
  const player = useDemoPlayer(factory, mode)
  return (
    <div className="space-y-4">
      <Tabs value={mode} onValueChange={setMode}>
        <TabsList>
          <TabsTrigger value="byte">字节序号与捎带</TabsTrigger>
          <TabsTrigger value="fast">快速重传</TabsTrigger>
        </TabsList>
      </Tabs>
      <DemoPlayer
        title="TCP 可靠传输"
        description="TCP 对字节编号，ACK 是下一个期望字节。它使用累积确认、缓存失序报文段、一个重传计时器，并在 3 次重复确认后快速重传。"
        player={player}
      />
      <Card>
        <CardHeader>
          <CardTitle>课件中的其他 TCP 要点</CardTitle>
        </CardHeader>
        <CardContent className="text-sm leading-7">
          <p>超时值约等于 EstimatedRTT + 4·DevRTT。重传会造成确认二义性，因此 Karn 算法不对重传段采样 RTT，并在超时后把定时器加倍。</p>
          <p>接收方可推迟确认，但最多 500 ms，且至少每隔一个报文段正常确认。RFC 2018 的选择确认可报告不连续数据块。</p>
        </CardContent>
      </Card>
    </div>
  )
}
