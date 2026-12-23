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
})
