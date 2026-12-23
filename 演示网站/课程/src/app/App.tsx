import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { AppLayout } from '../shared/layout/AppLayout'
import { rememberLecture } from '../shared/progress'
import { AppRoutes } from './routes'

export default function App() {
  const location = useLocation()

  useEffect(() => {
    const match = location.pathname.match(/^\/lectures\/(\d{2})$/)
    if (match) rememberLecture(match[1])
  }, [location.pathname])

  return (
    <AppLayout>
      <AppRoutes />
    </AppLayout>
  )
}
