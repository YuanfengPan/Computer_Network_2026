export function trimAnswer(value: string): string {
  return value.replace(/^\s+|\s+$/g, '')
}

export function sameText(left: string, right: string): boolean {
  return trimAnswer(left) === trimAnswer(right)
}

export function matchesAccepted(value: string, accepted: string[]): boolean {
  const trimmed = trimAnswer(value)
  return accepted.some((item) => trimAnswer(item) === trimmed)
}

export function uniqueSorted(values: string[]): string[] {
  return [...new Set(values)].sort()
}

export function withinTolerance(actual: number, expected: number, tolerance: number): boolean {
  return Number.isFinite(actual) && Math.abs(actual - expected) <= tolerance
}
