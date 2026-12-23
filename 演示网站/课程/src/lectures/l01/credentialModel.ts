export const CREDENTIAL_DURATION_MS = 14000

export type CredentialPhase = 'idle' | 'dump' | 'wash' | 'stuff' | 'result'

export interface FlyingRecord {
  id: string
  label: string
  x: number
  y: number
  visible: boolean
}

export interface CredentialFrame {
  phase: CredentialPhase
  phaseLabel: string
  caption: string
  stateId: string
  records: FlyingRecord[]
  siteA: string
  market: string
  siteB: string
  timerMs: number
  timerTotalMs: number
  loginOk: boolean | null
}

function clamp01(value: number): number {
  return Math.min(1, Math.max(0, value))
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t
}

export function credentialPhase(timeMs: number): CredentialPhase {
  if (timeMs < 800) return 'idle'
  if (timeMs < 4500) return 'dump'
  if (timeMs < 8000) return 'wash'
  if (timeMs < 11500) return 'stuff'
  return 'result'
}

export function credentialStateId(timeMs: number, samePassword: boolean): string {
  const phase = credentialPhase(timeMs)
  if (phase === 'dump' && timeMs >= 4000) return 'cred-after-dump'
  if (phase === 'wash' && timeMs >= 7500) return 'cred-after-wash'
  if (phase === 'result') return samePassword ? 'cred-stuff-same' : 'cred-stuff-diff'
  return `cred-${phase}`
}

export function credentialFrame(timeMs: number, samePassword: boolean): CredentialFrame {
  const phase = credentialPhase(timeMs)
  const records: FlyingRecord[] = [
    { id: 'r1', label: '账号甲', x: 120, y: 150, visible: false },
    { id: 'r2', label: '账号乙', x: 120, y: 190, visible: false },
    { id: 'r3', label: '账号丙', x: 120, y: 230, visible: false },
  ]

  if (phase === 'dump' || timeMs >= 4500) {
    const t = clamp01((timeMs - 800) / 3200)
    records.forEach((record, index) => {
      const local = clamp01((t - index * 0.12) / 0.7)
      record.visible = local > 0
      record.x = lerp(130, 330, local)
      record.y = lerp(150 + index * 36, 120 + index * 28, local)
    })
  }

  if (phase === 'wash' || timeMs >= 8000) {
    const t = clamp01((timeMs - 4500) / 3000)
    records.forEach((record, index) => {
      const local = clamp01((t - index * 0.1) / 0.75)
      record.visible = true
      record.x = lerp(330, 540, local)
      record.y = lerp(120 + index * 28, 90 + index * 30, local)
    })
  }

  if (phase === 'stuff' || timeMs >= 11500) {
    const t = clamp01((timeMs - 8000) / 3000)
    records.forEach((record, index) => {
      const local = clamp01((t - index * 0.12) / 0.7)
      record.visible = true
      record.x = lerp(540, 408, local)
      record.y = lerp(90 + index * 30, 236 + index * 32, local)
    })
  }

  const timerTotalMs = 3200
  let timerMs = 0
  if (phase === 'dump') timerMs = Math.min(timerTotalMs, timeMs - 800)
  else if (phase === 'wash') timerMs = Math.min(timerTotalMs, timeMs - 4500)
  else if (phase === 'stuff') timerMs = Math.min(timerTotalMs, timeMs - 8000)
  else if (phase === 'result') timerMs = timerTotalMs

  let caption = '网站 A 的用户库尚未被盗。播放后将按拖库、洗库、撞库三步展开。'
  let siteA = '用户库完好'
  let market = '黑产市场空闲'
  let siteB = '等待登录'
  let loginOk: boolean | null = null
  let phaseLabel = '尚未开始'

  if (phase === 'dump') {
    phaseLabel = '拖库'
    siteA = '用户资料正被盗走'
    caption = '拖库：攻击者盗走网站 A 的用户资料。记录正从数据库飞向攻击者。'
  } else if (phase === 'wash') {
    phaseLabel = '洗库'
    siteA = '用户库已被拖走'
    market = '数据正在变现'
    caption = '洗库：黑产把盗来的用户数据整理、出售、变现。记录正移向交易市场。'
  } else if (phase === 'stuff') {
    phaseLabel = '撞库'
    siteA = '用户库已被拖走'
    market = '凭证已售出'
    siteB = '正在尝试他人密码'
    caption = '撞库：攻击者拿泄露的账号密码到网站 B 碰运气。'
  } else if (phase === 'result') {
    phaseLabel = '撞库结果'
    siteA = '用户库已被拖走'
    market = '凭证已售出'
    loginOk = samePassword
    siteB = samePassword ? '相同密码登录成功' : '密码不同，登录失败'
    caption = samePassword
      ? '两站密码相同：撞库成功。课件提醒不要在不同网站使用同一密码。'
      : '两站密码不同：撞库失败。故障开关改变了后续结果。'
  }

  return {
    phase,
    phaseLabel,
    caption,
    stateId: credentialStateId(timeMs, samePassword),
    records,
    siteA,
    market,
    siteB,
    timerMs,
    timerTotalMs,
    loginOk,
  }
}
