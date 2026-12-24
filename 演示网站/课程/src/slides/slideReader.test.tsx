import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { SLIDE_DECKS } from './decks'
import { LectureSlideReader } from './LectureSlideReader'
import type { SlideQuestion } from './types'

const questionModules = import.meta.glob<{ default: SlideQuestion[] }>('./questions/l*.json', { eager: true })

function questionsForLecture(lectureId: string): SlideQuestion[] {
  return questionModules[`./questions/l${lectureId}.json`]?.default ?? []
}

describe('slide decks', () => {
  it('covers every lecture that has a courseware deck, including lecture 08', () => {
    expect(Object.keys(SLIDE_DECKS).sort()).toEqual(
      Array.from({ length: 21 }, (_, index) => String(index + 1).padStart(2, '0')),
    )
    expect(SLIDE_DECKS['08']?.pageCount).toBe(96)
  })

  it('has one question for every slide page', () => {
    for (const deck of Object.values(SLIDE_DECKS)) {
      const questions = questionsForLecture(deck.lectureId)
      expect(questions).toHaveLength(deck.pageCount)
      expect(questions.map((item) => item.page)).toEqual(
        Array.from({ length: deck.pageCount }, (_, index) => index + 1),
      )
      for (const question of questions) {
        expect(question.options).toHaveLength(4)
        expect(question.options.some((option) => option.id === question.answer)).toBe(true)
        expect(question.stem.length).toBeGreaterThan(4)
        expect(question.explanation.length).toBeGreaterThan(4)
        expect(question.quote.length).toBeGreaterThan(0)
      }
    }
    expect(Object.keys(questionModules)).toHaveLength(21)
  })
})

describe('LectureSlideReader', () => {
  it('changes the page and the question when moving to the next slide', async () => {
    render(<LectureSlideReader lectureId="01" />)

    const firstStem = questionsForLecture('01')[0].stem
    const secondStem = questionsForLecture('01')[1].stem
    await waitFor(() => {
      expect(screen.getByText(firstStem)).toBeInTheDocument()
    })
    expect(screen.getByText('第 1 / 73 页')).toBeInTheDocument()
    expect(screen.queryByText(/解析：/)).not.toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: '下一页' }))

    expect(screen.getByText('第 2 / 73 页')).toBeInTheDocument()
    expect(screen.getByText(secondStem)).toBeInTheDocument()
    expect(screen.queryByText(firstStem)).not.toBeInTheDocument()
  })

  it('hides the answer until submit, then grades the current page', async () => {
    render(<LectureSlideReader lectureId="01" />)
    await waitFor(() => {
      expect(screen.getByText(questionsForLecture('01')[0].stem)).toBeInTheDocument()
    })
    fireEvent.click(screen.getByRole('button', { name: '下一页' }))

    const question = questionsForLecture('01')[1]
    expect(screen.queryByText(/解析：/)).not.toBeInTheDocument()

    const correct = question.options.find((option) => option.id === question.answer)
    fireEvent.click(screen.getByRole('radio', { name: `${correct?.id}. ${correct?.text}` }))
    fireEvent.click(screen.getByRole('button', { name: '提交本题' }))

    expect(screen.getByText('回答正确')).toBeInTheDocument()
    expect(screen.getByText(`解析：${question.explanation}`)).toBeInTheDocument()
  })

  it('moves to the next page on a left swipe', async () => {
    render(<LectureSlideReader lectureId="01" />)
    await waitFor(() => {
      expect(screen.getByText('第 1 / 73 页')).toBeInTheDocument()
    })
    const stage = document.querySelector('[data-slide-stage]')
    expect(stage).toBeTruthy()
    fireEvent.touchStart(stage!, { changedTouches: [{ clientX: 240, clientY: 80 }] })
    fireEvent.touchEnd(stage!, { changedTouches: [{ clientX: 120, clientY: 86 }] })
    expect(screen.getByText('第 2 / 73 页')).toBeInTheDocument()
  })
})
