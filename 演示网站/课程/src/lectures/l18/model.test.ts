import { describe, expect, it } from 'vitest'
import { applyFrame, runLearning } from './model'

describe('lecture 18 switch learning', () => {
  it('floods an unknown unicast and then forwards after the reply is learned', () => {
    const results = runLearning(false)
    expect(results[0].action).toBe('flood')
    expect(results[0].table).toEqual([{ mac: 'MAC-A', port: 1, age: 1 }])
    expect(results[1].action).toBe('forward')
    expect(results[1].outPorts).toEqual([1])
    expect(results[2].action).toBe('forward')
    expect(results[2].outPorts).toEqual([2])
  })

  it('floods a broadcast frame and filters a frame whose destination is on the incoming port', () => {
    const flooded = runLearning(true)
    expect(flooded[0].action).toBe('flood')
    const filtered = applyFrame(
      [
        { mac: 'MAC-A', port: 1, age: 1 },
        { mac: 'MAC-B', port: 1, age: 1 },
      ],
      { src: 'MAC-B', dst: 'MAC-A', inPort: 1 },
      2,
    )
    expect(filtered.action).toBe('filter')
  })
})
