import { useEffect, useRef, type ReactNode } from 'react'
import { Pause, Play, RotateCcw, SkipForward } from 'lucide-react'

import { ProtocolCanvas } from '@/components/ProtocolCanvas'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Switch } from '@/components/ui/switch'
import { Label } from '@/components/ui/label'
import type { InjectFlags, Scene, Flight } from '@/engine/types'

interface PlayerState {
  scene: Scene
  flights: Flight[]
  caption: string
  log: string[]
  playing: boolean
  done: boolean
  busy: boolean
  flags: InjectFlags
  play: () => void
  pause: () => void
  stepOnce: () => void
  reset: () => void
  inject: (key: keyof InjectFlags) => void
}

export function DemoPlayer({
  title,
  description,
  player,
  injectPacketLoss = false,
  injectAckLoss = false,
  injectDelay = false,
  injectCorrupt = false,
  extraControls,
}: {
  title: string
  description: string
  player: PlayerState
  injectPacketLoss?: boolean
  injectAckLoss?: boolean
  injectDelay?: boolean
  injectCorrupt?: boolean
  extraControls?: ReactNode
}) {
  const logEndRef = useRef<HTMLDivElement>(null)
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ block: 'nearest' })
  }, [player.log.length])

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-wrap items-center gap-2">
          <CardTitle>{title}</CardTitle>
          {player.done ? <Badge variant="secondary">本轮结束</Badge> : null}
        </div>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <ProtocolCanvas scene={player.scene} flights={player.flights} />
        <p className="rounded-lg bg-secondary px-3 py-2 text-sm leading-6 text-secondary-foreground">{player.caption}</p>
        <div className="flex flex-wrap gap-2">
          {player.playing ? (
            <Button onClick={player.pause} variant="secondary">
              <Pause /> 暂停
            </Button>
          ) : (
            <Button onClick={player.play} disabled={player.done}>
              <Play /> 播放
            </Button>
          )}
          <Button onClick={player.stepOnce} variant="outline" disabled={player.busy || player.done}>
            <SkipForward /> 单步
          </Button>
          <Button onClick={player.reset} variant="outline">
            <RotateCcw /> 重置
          </Button>
        </div>
        {(injectPacketLoss || injectAckLoss || injectDelay || injectCorrupt || extraControls) && (
          <div className="grid gap-3 rounded-lg border bg-muted/40 p-3 sm:grid-cols-2">
            {injectPacketLoss ? (
              <FlagSwitch
                id={`${title}-pkt-loss`}
                label="下一数据包丢失"
                checked={player.flags.loseNextPacket}
                onCheckedChange={() => player.inject('loseNextPacket')}
              />
            ) : null}
            {injectAckLoss ? (
              <FlagSwitch
                id={`${title}-ack-loss`}
                label="下一确认丢失"
                checked={player.flags.loseNextAck}
                onCheckedChange={() => player.inject('loseNextAck')}
              />
            ) : null}
            {injectDelay ? (
              <FlagSwitch
                id={`${title}-delay`}
                label="下一确认延迟"
                checked={player.flags.delayNextAck}
                onCheckedChange={() => player.inject('delayNextAck')}
              />
            ) : null}
            {injectCorrupt ? (
              <FlagSwitch
                id={`${title}-corrupt`}
                label="下一数据包出错"
                checked={player.flags.corruptNextPacket}
                onCheckedChange={() => player.inject('corruptNextPacket')}
              />
            ) : null}
            {extraControls}
          </div>
        )}
        <div>
          <div className="mb-2 text-sm font-medium">事件记录</div>
          <ScrollArea className="h-36 rounded-lg border bg-card p-3">
            {player.log.length === 0 ? (
              <p className="text-muted-foreground text-sm">尚未开始。可先打开丢失或延迟开关，再播放。</p>
            ) : (
              <>
                <ol className="space-y-1 text-sm leading-6">
                  {player.log.map((line, index) => (
                    <li key={`${line}-${index}`}>
                      {index + 1}. {line}
                    </li>
                  ))}
                </ol>
                <div ref={logEndRef} />
              </>
            )}
          </ScrollArea>
        </div>
      </CardContent>
    </Card>
  )
}

function FlagSwitch({
  id,
  label,
  checked,
  onCheckedChange,
}: {
  id: string
  label: string
  checked: boolean
  onCheckedChange: () => void
}) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-md bg-card px-3 py-2">
      <Label htmlFor={id}>{label}</Label>
      <Switch id={id} checked={checked} onCheckedChange={onCheckedChange} />
    </div>
  )
}
