import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { AppLayout } from '../shared/layout/AppLayout'
import { rememberLecture } from '../shared/progress'
import { LectureSlideReader } from '../slides/LectureSlideReader'
import { AppRoutes } from './routes'

export default function App() {
  const location = useLocation()
  const lectureId = location.pathname.match(/^\/lectures\/(\d{2})$/)?.[1]

  useEffect(() => {
    if (lectureId) rememberLecture(lectureId)
  }, [lectureId])

  return (
    <AppLayout>
      {lectureId ? <LectureSlideReader key={lectureId} lectureId={lectureId} /> : null}
      <AppRoutes />
    </AppLayout>
  )
}
