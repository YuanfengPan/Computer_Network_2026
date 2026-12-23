export type ScoreScene = 'term' | 'steps' | 'proof'
export type AnswerFocus = 'incomplete' | 'complete'

export interface ScoreChip {
  id: string
  label: string
  x: number
  y: number
}

export interface ScoreView {
  stateId: string
  caption: string
  clockLabel: string
  incompleteLines: string[]
  completeLines: string[]
  incompleteScore: number
  completeScore: number
  maxScore: number
  chips: ScoreChip[]
  events: { id: string; text: string; at: number }[]
  durationMs: number
}

interface Beat {
  at: number
  stateId: string
  caption: string
  incompleteLines: string[]
  completeLines: string[]
  incompleteScore: number
  completeScore: number
  event: string
  chip?: string
}

const DURATION = 12000

function beatsFor(scene: ScoreScene): { maxScore: number; beats: Beat[] } {
  if (scene === 'term') {
    return {
      maxScore: 3,
      beats: [
        {
          at: 0,
          stateId: 'l21-term-start',
          caption: '名词解释要求每个名词用一句话写出最核心的意思。下面对照同一道 RTP、RTSP、RTCP 题的两种写法。',
          incompleteLines: ['尚未作答'],
          completeLines: ['尚未作答'],
          incompleteScore: 0,
          completeScore: 0,
          event: '开始对照名词解释',
        },
        {
          at: 1800,
          stateId: 'l21-term-writing',
          caption: '缺步骤的答卷只写了缩写展开，没有点名多媒体，也没有写出核心功能。完整答卷按一句话写出核心意思。',
          incompleteLines: ['RTP 是一种传输协议', 'RTSP 和 RTCP 也与播放有关'],
          completeLines: ['RTP：多媒体数据传输协议'],
          incompleteScore: 0,
          completeScore: 1,
          event: '完整答卷写出 RTP 的核心意思',
          chip: 'RTP 核心功能',
        },
        {
          at: 4200,
          stateId: 'l21-term-partial',
          caption: '得分要求是：点名多媒体；写出每个协议的核心功能；没有错误地添油加醋。缺步骤答卷这三项都还没满足。',
          incompleteLines: ['RTP 是一种传输协议', 'RTSP 和 RTCP 也与播放有关', '另外它们都很可靠并且加密'],
          completeLines: [
            'RTP：多媒体数据传输协议',
            'RTSP：多媒体播放状态控制协议，如暂停、继续、后退',
          ],
          incompleteScore: 0,
          completeScore: 2,
          event: '缺步骤答卷出现错误添油加醋',
          chip: 'RTSP 核心功能',
        },
        {
          at: 7200,
          stateId: 'l21-term-scored',
          caption: '完整答卷三点都写到，得 3 分。缺步骤答卷没有点名多媒体，核心功能也不完整，并且写入了课件未给出的错误说法，得 0 分。',
          incompleteLines: ['RTP 是一种传输协议', '没有点名多媒体', '错误地写入可靠与加密'],
          completeLines: [
            'RTP：多媒体数据传输协议',
            'RTSP：多媒体播放状态控制协议',
            'RTCP：多媒体数据传输控制协议，做服务质量监控和媒体同步',
          ],
          incompleteScore: 0,
          completeScore: 3,
          event: '名词解释对照给分结束',
          chip: 'RTCP 核心功能',
        },
      ],
    }
  }

  if (scene === 'steps') {
    return {
      maxScore: 8,
      beats: [
        {
          at: 0,
          stateId: 'l21-steps-start',
          caption: '问答和计算题有部分分。课件例子要求：新无线主机发送用户数据前，写出准备步骤和消息；广播要显式指出。',
          incompleteLines: ['尚未作答'],
          completeLines: ['尚未作答'],
          incompleteScore: 0,
          completeScore: 0,
          event: '开始对照步骤题',
        },
        {
          at: 2000,
          stateId: 'l21-steps-partial',
          caption: '只写“先连上网络再发数据”拿不到步骤分。完整答卷先写连接 AP，主动关联或被动关联都可以。',
          incompleteLines: ['先连上网络，然后发送数据'],
          completeLines: ['第一步：连接 AP', '主动关联或被动关联均可'],
          incompleteScore: 0,
          completeScore: 2,
          event: '完整答卷写出连接 AP',
          chip: '连接 AP 2 分',
        },
        {
          at: 4800,
          stateId: 'l21-steps-dhcp',
          caption: '获取 IP 要写出 DHCP 四步。缺步骤答卷跳过了消息名称。',
          incompleteLines: ['先连上网络，然后发送数据', '地址是自动获得的'],
          completeLines: ['第一步：连接 AP', '第二步：DHCP Discover、Offer、Request、ACK', '广播 Discover 与 Request'],
          incompleteScore: 1,
          completeScore: 5,
          event: '完整答卷写出 DHCP 四步和广播',
          chip: 'DHCP 四步',
        },
        {
          at: 7800,
          stateId: 'l21-steps-scored',
          caption: '完整答卷补上 ARP 获取网关 MAC，并指出 ARP 查询是广播，共 8 分。缺步骤答卷只有笼统描述，部分分很少。',
          incompleteLines: ['先连上网络，然后发送数据', '没有写出关联、DHCP、ARP 的消息'],
          completeLines: [
            '连接 AP',
            'DHCP 四步获取 IP',
            'ARP 获取网关 MAC',
            '广播消息已显式指出',
          ],
          incompleteScore: 1,
          completeScore: 8,
          event: '步骤题对照给分结束',
          chip: 'ARP 步骤',
        },
      ],
    }
  }

  return {
    maxScore: 15,
    beats: [
      {
        at: 0,
        stateId: 'l21-proof-start',
        caption: '证明题要求逻辑推理完整。窗口均为 3、序号 0 到 3 时，要分别判断 GBN 与 SR，并按给分点书写。',
        incompleteLines: ['尚未作答'],
        completeLines: ['尚未作答'],
        incompleteScore: 0,
        completeScore: 0,
        event: '开始对照证明题',
      },
      {
        at: 1800,
        stateId: 'l21-proof-conclusion',
        caption: '只写结论不够。课件给分是 GBN 可行 2 分、SR 不可行 2 分，后面还要证明、反例和改进。',
        incompleteLines: ['GBN 可行，SR 不可行'],
        completeLines: ['结论：GBN 可行 2 分', '结论：SR 不可行 2 分'],
        incompleteScore: 2,
        completeScore: 4,
        event: '完整答卷先写出两个结论',
        chip: '结论 4 分',
      },
      {
        at: 4600,
        stateId: 'l21-proof-gbn',
        caption: 'GBN 证明要考虑最坏情况，并说明不缓存乱序、超时重传窗口内全部报文，因此重传序号只需与接收方等待序号不同。',
        incompleteLines: ['GBN 可行，SR 不可行', '因为序号比窗口大'],
        completeLines: [
          '最坏情况：收发窗口对应不同报文',
          'GBN 不缓存乱序，超时重传全部',
          '重传序号与等待序号 m 不同即可',
        ],
        incompleteScore: 3,
        completeScore: 8,
        event: '完整答卷写出 GBN 证明的关键步骤',
        chip: 'GBN 证明 4 分',
      },
      {
        at: 7600,
        stateId: 'l21-proof-sr',
        caption: 'SR 不可行必须给出反例：确认丢失后，旧窗口的重传序号落入已经前移的接收窗口，被当成新数据。',
        incompleteLines: ['GBN 可行，SR 不可行', '没有反例，也没有改进'],
        completeLines: ['SR 反例：旧序号 0 落入新接收窗口', '接收方误当成新报文'],
        incompleteScore: 3,
        completeScore: 12,
        event: '完整答卷给出 SR 反例',
        chip: 'SR 反例 4 分',
      },
      {
        at: 10000,
        stateId: 'l21-proof-scored',
        caption: '完整推理再提出序号范围的改进，共 15 分。缺步骤答卷缺少证明、反例和改进，只能拿到很少的步骤分。分析完全正确时，即使没有单独写出 GBN 性质名称，证明部分仍可拿满 4 分。',
        incompleteLines: ['只写了结论和一句含糊理由', '得分停留在部分结论分'],
        completeLines: ['GBN 证明完整', 'SR 反例完整', '提出序号范围改进', '合计 15 分'],
        incompleteScore: 3,
        completeScore: 15,
        event: '证明题对照给分结束',
        chip: '改进 3 分',
      },
    ],
  }
}

export function scoreDuration(): number {
  return DURATION
}

export function scoreView(timeMs: number, scene: ScoreScene, focus: AnswerFocus): ScoreView {
  const { maxScore, beats } = beatsFor(scene)
  const clamped = Math.min(Math.max(0, timeMs), DURATION)
  let current = beats[0]
  for (const beat of beats) {
    if (beat.at <= clamped) current = beat
    else break
  }

  const chips: ScoreChip[] = beats
    .filter((beat) => beat.chip && beat.at <= clamped)
    .map((beat, index) => {
      const local = Math.min(1, (clamped - beat.at) / 900)
      const targetX = focus === 'complete' ? 700 : 250
      return {
        id: `${beat.stateId}-chip`,
        label: beat.chip ?? '',
        x: 470 + (targetX - 470) * local,
        y: 36 + index * 28,
      }
    })

  const focusScore = focus === 'complete' ? current.completeScore : current.incompleteScore
  const caption = `${current.caption} 当前评阅「${focus === 'complete' ? '完整推理' : '缺步骤'}」，这一侧得分 ${focusScore} / ${maxScore}。`

  return {
    stateId: current.stateId,
    caption,
    clockLabel: `给分时钟 ${(clamped / 1000).toFixed(1)} 秒`,
    incompleteLines: current.incompleteLines,
    completeLines: current.completeLines,
    incompleteScore: current.incompleteScore,
    completeScore: current.completeScore,
    maxScore,
    chips,
    events: beats.filter((beat) => beat.at <= clamped).map((beat) => ({ id: beat.stateId, text: beat.event, at: beat.at })),
    durationMs: DURATION,
  }
}
