import { lazy, Suspense, type ReactNode } from 'react'
import { Route, Routes } from 'react-router-dom'
import { Spin } from 'antd'
import { HomePage } from './HomePage'
import { NotFoundPage } from './NotFoundPage'

const Lecture01 = lazy(() => import('../lectures/l01'))
const Lecture02 = lazy(() => import('../lectures/l02'))
const Lecture03 = lazy(() => import('../lectures/l03'))
const Lecture04 = lazy(() => import('../lectures/l04'))
const Lecture05 = lazy(() => import('../lectures/l05'))
const Lecture06 = lazy(() => import('../lectures/l06'))
const Lecture07 = lazy(() => import('../lectures/l07'))
const Lecture08 = lazy(() => import('../lectures/l08'))
const Lecture09 = lazy(() => import('../lectures/l09'))
const Lecture10 = lazy(() => import('../lectures/l10'))
const Lecture11 = lazy(() => import('../lectures/l11'))
const Lecture12 = lazy(() => import('../lectures/l12'))
const Lecture13 = lazy(() => import('../lectures/l13'))
const Lecture14 = lazy(() => import('../lectures/l14'))
const Lecture15 = lazy(() => import('../lectures/l15'))
const Lecture16 = lazy(() => import('../lectures/l16'))
const Lecture17 = lazy(() => import('../lectures/l17'))
const Lecture18 = lazy(() => import('../lectures/l18'))
const Lecture19 = lazy(() => import('../lectures/l19'))
const Lecture20 = lazy(() => import('../lectures/l20'))
const Lecture21 = lazy(() => import('../lectures/l21'))

const LabsOverview = lazy(() => import('../labs'))
const CmakeGitPage = lazy(() => import('../labs/CmakeGitPage'))
const Lab0Page = lazy(() => import('../labs/Lab0Page'))
const SocketLabPage = lazy(() => import('../labs/SocketLabPage'))
const Lab1Page = lazy(() => import('../labs/Lab1Page'))

const ReviewOverview = lazy(() => import('../review'))
const SyllabusPage = lazy(() => import('../review/SyllabusPage'))
const KnowledgePage = lazy(() => import('../review/KnowledgePage'))
const ExamSkillsPage = lazy(() => import('../review/ExamSkillsPage'))
const Exam2022Page = lazy(() => import('../review/Exam2022Page'))

const PracticeOverview = lazy(() => import('../practice'))
const PracticeExam = lazy(() => import('../practice/ExamPage'))
const Practice01 = lazy(() => import('../practice/p01'))
const Practice02 = lazy(() => import('../practice/p02'))
const Practice03 = lazy(() => import('../practice/p03'))
const Practice04 = lazy(() => import('../practice/p04'))
const Practice05 = lazy(() => import('../practice/p05'))
const Practice06 = lazy(() => import('../practice/p06'))
const Practice07 = lazy(() => import('../practice/p07'))
const Practice08 = lazy(() => import('../practice/p08'))
const Practice09 = lazy(() => import('../practice/p09'))
const Practice10 = lazy(() => import('../practice/p10'))
const Practice11 = lazy(() => import('../practice/p11'))
const Practice12 = lazy(() => import('../practice/p12'))
const Practice13 = lazy(() => import('../practice/p13'))
const Practice14 = lazy(() => import('../practice/p14'))
const Practice15 = lazy(() => import('../practice/p15'))
const Practice16 = lazy(() => import('../practice/p16'))
const Practice17 = lazy(() => import('../practice/p17'))
const Practice18 = lazy(() => import('../practice/p18'))
const Practice19 = lazy(() => import('../practice/p19'))
const Practice20 = lazy(() => import('../practice/p20'))
const Practice21 = lazy(() => import('../practice/p21'))

function LazyPage({ children }: { children: ReactNode }) {
  return <Suspense fallback={<Spin description="正在打开页面" />}>{children}</Suspense>
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/lectures/01" element={<LazyPage><Lecture01 /></LazyPage>} />
      <Route path="/lectures/02" element={<LazyPage><Lecture02 /></LazyPage>} />
      <Route path="/lectures/03" element={<LazyPage><Lecture03 /></LazyPage>} />
      <Route path="/lectures/04" element={<LazyPage><Lecture04 /></LazyPage>} />
      <Route path="/lectures/05" element={<LazyPage><Lecture05 /></LazyPage>} />
      <Route path="/lectures/06" element={<LazyPage><Lecture06 /></LazyPage>} />
      <Route path="/lectures/07" element={<LazyPage><Lecture07 /></LazyPage>} />
      <Route path="/lectures/08" element={<LazyPage><Lecture08 /></LazyPage>} />
      <Route path="/lectures/09" element={<LazyPage><Lecture09 /></LazyPage>} />
      <Route path="/lectures/10" element={<LazyPage><Lecture10 /></LazyPage>} />
      <Route path="/lectures/11" element={<LazyPage><Lecture11 /></LazyPage>} />
      <Route path="/lectures/12" element={<LazyPage><Lecture12 /></LazyPage>} />
      <Route path="/lectures/13" element={<LazyPage><Lecture13 /></LazyPage>} />
      <Route path="/lectures/14" element={<LazyPage><Lecture14 /></LazyPage>} />
      <Route path="/lectures/15" element={<LazyPage><Lecture15 /></LazyPage>} />
      <Route path="/lectures/16" element={<LazyPage><Lecture16 /></LazyPage>} />
      <Route path="/lectures/17" element={<LazyPage><Lecture17 /></LazyPage>} />
      <Route path="/lectures/18" element={<LazyPage><Lecture18 /></LazyPage>} />
      <Route path="/lectures/19" element={<LazyPage><Lecture19 /></LazyPage>} />
      <Route path="/lectures/20" element={<LazyPage><Lecture20 /></LazyPage>} />
      <Route path="/lectures/21" element={<LazyPage><Lecture21 /></LazyPage>} />
      <Route path="/labs" element={<LazyPage><LabsOverview /></LazyPage>} />
      <Route path="/labs/cmake-git" element={<LazyPage><CmakeGitPage /></LazyPage>} />
      <Route path="/labs/lab0" element={<LazyPage><Lab0Page /></LazyPage>} />
      <Route path="/labs/socket" element={<LazyPage><SocketLabPage /></LazyPage>} />
      <Route path="/labs/lab1" element={<LazyPage><Lab1Page /></LazyPage>} />
      <Route path="/review" element={<LazyPage><ReviewOverview /></LazyPage>} />
      <Route path="/review/syllabus" element={<LazyPage><SyllabusPage /></LazyPage>} />
      <Route path="/review/knowledge" element={<LazyPage><KnowledgePage /></LazyPage>} />
      <Route path="/review/exam-skills" element={<LazyPage><ExamSkillsPage /></LazyPage>} />
      <Route path="/review/2022" element={<LazyPage><Exam2022Page /></LazyPage>} />
      <Route path="/practice" element={<LazyPage><PracticeOverview /></LazyPage>} />
      <Route path="/practice/exam" element={<LazyPage><PracticeExam /></LazyPage>} />
      <Route path="/practice/01" element={<LazyPage><Practice01 /></LazyPage>} />
      <Route path="/practice/02" element={<LazyPage><Practice02 /></LazyPage>} />
      <Route path="/practice/03" element={<LazyPage><Practice03 /></LazyPage>} />
      <Route path="/practice/04" element={<LazyPage><Practice04 /></LazyPage>} />
      <Route path="/practice/05" element={<LazyPage><Practice05 /></LazyPage>} />
      <Route path="/practice/06" element={<LazyPage><Practice06 /></LazyPage>} />
      <Route path="/practice/07" element={<LazyPage><Practice07 /></LazyPage>} />
      <Route path="/practice/08" element={<LazyPage><Practice08 /></LazyPage>} />
      <Route path="/practice/09" element={<LazyPage><Practice09 /></LazyPage>} />
      <Route path="/practice/10" element={<LazyPage><Practice10 /></LazyPage>} />
      <Route path="/practice/11" element={<LazyPage><Practice11 /></LazyPage>} />
      <Route path="/practice/12" element={<LazyPage><Practice12 /></LazyPage>} />
      <Route path="/practice/13" element={<LazyPage><Practice13 /></LazyPage>} />
      <Route path="/practice/14" element={<LazyPage><Practice14 /></LazyPage>} />
      <Route path="/practice/15" element={<LazyPage><Practice15 /></LazyPage>} />
      <Route path="/practice/16" element={<LazyPage><Practice16 /></LazyPage>} />
      <Route path="/practice/17" element={<LazyPage><Practice17 /></LazyPage>} />
      <Route path="/practice/18" element={<LazyPage><Practice18 /></LazyPage>} />
      <Route path="/practice/19" element={<LazyPage><Practice19 /></LazyPage>} />
      <Route path="/practice/20" element={<LazyPage><Practice20 /></LazyPage>} />
      <Route path="/practice/21" element={<LazyPage><Practice21 /></LazyPage>} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
