import { useEffect, useRef, useState, type TouchEvent } from 'react'
import { Button, Typography } from 'antd'
import { LeftOutlined, RightOutlined } from '@ant-design/icons'
import { slideDeck, slideImageSrc } from './decks'
import { loadLectureQuestions } from './loadQuestions'
import { SlideQuestionPanel } from './SlideQuestionPanel'
import type { SlideQuestion } from './types'

const { Paragraph, Title, Text } = Typography

const SWIPE_PX = 40

export function LectureSlideReader({ lectureId }: { lectureId: string }) {
  const deck = slideDeck(lectureId)
  const [questions, setQuestions] = useState<SlideQuestion[]>([])
  const [page, setPage] = useState(1)
  const [zoomed, setZoomed] = useState(false)
  const touchStart = useRef<{ x: number; y: number } | null>(null)

  useEffect(() => {
    let cancelled = false
    loadLectureQuestions(lectureId).then((loaded) => {
      if (!cancelled) setQuestions(loaded)
    })
    return () => {
      cancelled = true
    }
  }, [lectureId])

  if (!deck) return null

  const question = questions.find((item) => item.page === page)
  const last = deck.pageCount

  const go = (next: number) => {
    const clamped = Math.min(last, Math.max(1, next))
    setPage(clamped)
    setZoomed(false)
  }

  const onTouchStart = (event: TouchEvent) => {
    const touch = event.changedTouches[0]
    touchStart.current = { x: touch.clientX, y: touch.clientY }
  }

  const onTouchEnd = (event: TouchEvent) => {
    const start = touchStart.current
    touchStart.current = null
    if (!start) return
    const touch = event.changedTouches[0]
    const dx = touch.clientX - start.x
    const dy = touch.clientY - start.y
    if (Math.abs(dx) < SWIPE_PX || Math.abs(dx) < Math.abs(dy)) return
    if (dx < 0) go(page + 1)
    else go(page - 1)
  }

  return (
    <section className="slide-reader course-page" aria-label="本讲课件" data-slide-reader={lectureId}>
      <Title level={3} style={{ marginTop: 0 }}>
        本讲课件
      </Title>
      <Paragraph type="secondary" style={{ marginBottom: 8 }}>
        左右滑动或使用上一页、下一页，按页阅读课件。每一页配一道不定项练习题。点按幻灯片可放大。
      </Paragraph>
      <div
        className="slide-reader-stage"
        data-slide-stage=""
        onTouchStart={onTouchStart}
        onTouchEnd={onTouchEnd}
      >
        <button
          type="button"
          className="slide-reader-image-button"
          onClick={() => setZoomed(true)}
          aria-label={`放大第 ${page} 页幻灯片`}
        >
          <img
            src={slideImageSrc(lectureId, page)}
            alt={`讲次 ${lectureId} 课件第 ${page} 页`}
            data-slide-page={page}
          />
        </button>
      </div>
      <div className="slide-reader-controls">
        <Button icon={<LeftOutlined />} onClick={() => go(page - 1)} disabled={page <= 1} aria-label="上一页">
          上一页
        </Button>
        <Text className="slide-reader-page" data-slide-page-label="">
          第 {page} / {last} 页
        </Text>
        <Button onClick={() => go(page + 1)} disabled={page >= last} aria-label="下一页">
          下一页
          <RightOutlined />
        </Button>
      </div>
      {question ? (
        <SlideQuestionPanel key={`${lectureId}-${page}`} lectureId={lectureId} question={question} />
      ) : (
        <Paragraph type="secondary">正在载入本页练习。</Paragraph>
      )}
      {zoomed ? (
        <div
          className="slide-reader-zoom"
          role="dialog"
          aria-label={`第 ${page} 页幻灯片放大`}
          onClick={() => setZoomed(false)}
        >
          <img src={slideImageSrc(lectureId, page)} alt={`讲次 ${lectureId} 课件第 ${page} 页放大`} />
        </div>
      ) : null}
    </section>
  )
}
