import type { Scene, Simulator, StepResult } from '@/engine/types'

export function scriptedSim(initial: Scene, steps: StepResult[]): Simulator {
  let index = 0
  let current = initial
  return {
    reset() {
      index = 0
      current = initial
    },
    scene() {
      return current
    },
    done() {
      return index >= steps.length
    },
    next() {
      if (index >= steps.length) return null
      const step = steps[index]
      index += 1
      current = step.sceneAfter
      return step
    },
  }
}
