import { describe, expect, it } from 'vitest'
import { credentialFrame, credentialStateId } from './credentialModel'
import { internetFrame, internetStateId, visibleNodeIds, yearAt } from './internetModel'
import { lecture01Questions } from './questions'
import { checkAnswer } from '../../shared/checker'

describe('lecture 01 models', () => {
  it('year clock advances with time', () => {
    expect(yearAt(0, 'global')).toBeCloseTo(1968)
    expect(yearAt(9000, 'global')).toBeGreaterThan(yearAt(3000, 'global'))
  })

  it('1969 window only shows the four original nodes', () => {
    const frame = internetFrame(500, 'global')
    expect(frame.year).toBeGreaterThanOrEqual(1969)
    expect(frame.year).toBeLessThan(1972)
    expect(internetStateId(frame.year, 'global')).toBe('internet-1969-four-nodes')
    expect(visibleNodeIds(frame).sort()).toEqual(['sri', 'ucla', 'ucsb', 'utah'])
  })

  it('credential records move and the reuse switch changes the result', () => {
    const flying = credentialFrame(2000, true)
    const later = credentialFrame(3200, true)
    expect(later.records[0].x).toBeGreaterThan(flying.records[0].x)
    expect(credentialStateId(14000, true)).toBe('cred-stuff-same')
    expect(credentialFrame(14000, false).loginOk).toBe(false)
    expect(credentialFrame(14000, true).timerMs).toBeGreaterThan(credentialFrame(9000, true).timerMs - 3200)
  })

  it('has 8 questions and grades a correct fill', () => {
    expect(lecture01Questions).toHaveLength(8)
    const fill = lecture01Questions.find((question) => question.id === 'l01-q7')
    expect(fill?.kind).toBe('fill')
    if (fill?.kind === 'fill') {
      expect(checkAnswer(fill, { kind: 'fill', value: '60' }).correct).toBe(true)
      expect(checkAnswer(fill, { kind: 'fill', value: '40' }).correct).toBe(false)
    }
  })
})
