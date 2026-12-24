import type { SlideQuestion } from './types'

const loaders = import.meta.glob<{ default: SlideQuestion[] }>('./questions/l*.json')

export async function loadLectureQuestions(lectureId: string): Promise<SlideQuestion[]> {
  const load = loaders[`./questions/l${lectureId}.json`]
  if (!load) return []
  const loaded = await load()
  return loaded.default
}
