import { useTimelinePlayer } from './useTimelinePlayer'

export function useStepPlayer(totalSteps: number, intervalMs = 900) {
  const lastIndex = Math.max(0, totalSteps - 1)
  const durationMs = Math.max(intervalMs, lastIndex * intervalMs)
  const player = useTimelinePlayer(durationMs, intervalMs)
  const stepIndex = Math.min(lastIndex, Math.floor(player.timeMs / intervalMs + 1e-6))

  return {
    ...player,
    stepIndex,
    canStep: stepIndex < lastIndex,
  }
}
