import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { PlayerShell } from './PlayerShell'

describe('PlayerShell', () => {
  it('keeps pause, step, and reset available and reports a frozen moment', () => {
    render(
      <PlayerShell
        title="播放器外壳"
        caption="暂停后应停在当前时刻。"
        playing={false}
        canStep
        timeMs={640}
        durationMs={2000}
        canvas={<div>画布</div>}
        events={[]}
        onPlay={vi.fn()}
        onPause={vi.fn()}
        onStep={vi.fn()}
        onReset={vi.fn()}
      />,
    )

    expect(screen.getByRole('button', { name: /播放/ })).toBeTruthy()
    expect(screen.getByRole('button', { name: /单步/ })).toBeTruthy()
    expect(screen.getByRole('button', { name: /重置/ })).toBeTruthy()
    expect(screen.getByText(/已暂停，画面停在这一刻/)).toBeTruthy()
    expect(screen.getByText(/当前时刻 0.6 秒/)).toBeTruthy()
  })

  it('shows the current slide and step question from the same shell moment', () => {
    render(
      <PlayerShell
        title="同步播放"
        caption="正在发出 GET /index.html。"
        playing={false}
        canStep
        timeMs={1200}
        durationMs={7500}
        canvas={<div>画布</div>}
        events={[]}
        slide={{ page: 43, src: '/slides/l03/page-43.png', alt: 'HTTP1.0执行过程' }}
        stepId="v10-o0-get"
        stepQuestion={<div>这一请求在取哪个对象？</div>}
        onPlay={vi.fn()}
        onPause={vi.fn()}
        onStep={vi.fn()}
        onReset={vi.fn()}
      />,
    )

    expect(screen.getByText('第 43 页 · 点按可放大')).toBeTruthy()
    expect(screen.getByAltText('HTTP1.0执行过程').getAttribute('data-slide-page')).toBe('43')
    expect(screen.getByText('正在发出 GET /index.html。')).toBeTruthy()
    expect(screen.getByText('这一请求在取哪个对象？')).toBeTruthy()
    expect(screen.getByText(/已暂停，画面停在这一刻/)).toBeTruthy()
  })
})
