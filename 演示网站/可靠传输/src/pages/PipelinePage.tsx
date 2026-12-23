import { useMemo, useState } from 'react'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Slider } from '@/components/ui/slider'

export function PipelinePage() {
  const [frameBits, setFrameBits] = useState(1000)
  const [rate, setRate] = useState(1_000_000)
  const [delayMs, setDelayMs] = useState(270)
  const [window, setWindow] = useState(3)

  const stats = useMemo(() => {
    const tx = frameBits / rate
    const rtt = (2 * delayMs) / 1000
    const stopWait = tx / (tx + rtt)
    const pipelined = Math.min(1, (window * tx) / (tx + rtt))
    return { tx, rtt, stopWait, pipelined }
  }, [frameBits, rate, delayMs, window])

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>停等效率与流水线</CardTitle>
          <CardDescription>
            停等协议发送一个分组后要空等 RTT。信道利用率约为 F / (F + R·RTT)。流水线允许同时有多个未确认分组。
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-4 md:grid-cols-2">
          <NumberField label="帧长 F（bit）" value={frameBits} onChange={setFrameBits} />
          <NumberField label="发送速率 R（bit/s）" value={rate} onChange={setRate} />
          <NumberField label="单向传播时延 I（ms）" value={delayMs} onChange={setDelayMs} />
          <div className="space-y-2">
            <Label>流水线窗口：{window} 个分组</Label>
            <Slider min={1} max={8} step={1} value={[window]} onValueChange={(value) => setWindow(value[0] ?? 1)} />
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-3">
        <Stat title="发送时间 F/R" value={`${(stats.tx * 1000).toFixed(2)} ms`} />
        <Stat title="往返时延 RTT" value={`${(stats.rtt * 1000).toFixed(0)} ms`} />
        <Stat title="停等利用率" value={stats.stopWait.toFixed(4)} />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>长肥网络例子</CardTitle>
          <CardDescription>
            课件例子：F=1000 bit，R=1 Mbps，I=270 ms。一帧只需 1 ms，却要约 541 ms 才能收到确认，利用率约 1/541。
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <UtilBar label="停等" value={stats.stopWait} />
          <UtilBar label={`${window} 分组流水线（理想上限）`} value={stats.pipelined} />
          <p className="text-muted-foreground text-sm leading-6">
            课件指出：3 分组流水线的利用率大约是停等的 3 倍。增大帧长也能提高利用率，但帧越长，出错后重传代价越高。窗口 N 还会受到后续流量控制与拥塞控制的限制，这就是滑动窗口。
          </p>
        </CardContent>
      </Card>
    </div>
  )
}

function NumberField({ label, value, onChange }: { label: string; value: number; onChange: (value: number) => void }) {
  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      <Input type="number" value={value} onChange={(event) => onChange(Number(event.target.value) || 0)} />
    </div>
  )
}

function Stat({ title, value }: { title: string; value: string }) {
  return (
    <Card>
      <CardHeader>
        <CardDescription>{title}</CardDescription>
        <CardTitle>{value}</CardTitle>
      </CardHeader>
    </Card>
  )
}

function UtilBar({ label, value }: { label: string; value: number }) {
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-sm">
        <span>{label}</span>
        <Badge variant="secondary">{(value * 100).toFixed(2)}%</Badge>
      </div>
      <div className="bg-muted h-3 overflow-hidden rounded-full">
        <div className="bg-primary h-full" style={{ width: `${Math.max(1, value * 100)}%` }} />
      </div>
    </div>
  )
}
