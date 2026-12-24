import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { StepQuestionPanel } from './StepQuestionPanel'
import { httpStepAt } from './steps'

describe('lecture 03 step question', () => {
  it('does not show the answer before submit, then grades the current GET step', () => {
    const step = httpStepAt('v10', 1200, { revisit: false, cacheHit: false, modified: false })
    render(<StepQuestionPanel step={step} currentStepId={step.id} demoState="l03-http10-running" />)

    expect(screen.queryByText(/解析/)).toBeNull()
    fireEvent.change(screen.getByPlaceholderText('填写答案'), { target: { value: 'index.html' } })
    fireEvent.click(screen.getByRole('button', { name: '提交本题' }))
    expect(screen.getByText('回答正确')).toBeTruthy()
    expect(screen.getByText(/出处：.*第 43 页/)).toBeTruthy()
  })

  it('refuses to score when the clock has already left the submitted step', () => {
    const step = httpStepAt('v10', 1200, { revisit: false, cacheHit: false, modified: false })
    render(<StepQuestionPanel step={step} currentStepId="v10-o0-resp" demoState="l03-http10-running" />)
    fireEvent.click(screen.getByRole('button', { name: '提交本题' }))
    expect(screen.getByText('步骤不一致，本题尚未判分')).toBeTruthy()
    expect(screen.queryByText('回答正确')).toBeNull()
  })
})
