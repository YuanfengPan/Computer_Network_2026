const LAST_LECTURE_KEY = 'cn2026-course-last-lecture'

export function rememberLecture(id: string) {
  try {
    localStorage.setItem(LAST_LECTURE_KEY, id)
  } catch {
    // 浏览器禁用本地存储时，继续学习入口退回第一讲。
  }
}

export function readLastLectureId(): string | null {
  try {
    return localStorage.getItem(LAST_LECTURE_KEY)
  } catch {
    return null
  }
}
