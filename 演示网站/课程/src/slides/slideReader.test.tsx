import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { SLIDE_DECKS } from './decks'
import { LectureSlideReader } from './LectureSlideReader'
import type { SlideQuestion } from './types'

const questionModules = import.meta.glob<{ default: SlideQuestion[] }>('./questions/l*.json', { eager: true })

const VAGUE_STEM = /写明了|本页给出了下列哪些|本页标出了哪些|下列哪些说法|与这一页画面一致|关于本页，下列说法正确的是|本页课件的标题是下列哪一项|列出或说明的内容/
const STOCK_DISTRACTOR = /以太网最小帧长64字节的推导步骤|以外的另一取值|与课件相反|的相反主题|的准备阶段/

function questionsForLecture(lectureId: string): SlideQuestion[] {
  return questionModules[`./questions/l${lectureId}.json`]?.default ?? []
}

function optionLabel(question: SlideQuestion, id: string): string {
  const option = question.options.find((item) => item.id === id)
  return `${option?.id}. ${option?.text}`
}

describe('slide decks', () => {
  it('covers every lecture that has a courseware deck, including lecture 08', () => {
    expect(Object.keys(SLIDE_DECKS).sort()).toEqual(
      Array.from({ length: 21 }, (_, index) => String(index + 1).padStart(2, '0')),
    )
    expect(SLIDE_DECKS['08']?.pageCount).toBe(96)
  })

  it('has one 不定项 question for every slide page, with a named stem and an answer set', () => {
    let multi = 0
    for (const deck of Object.values(SLIDE_DECKS)) {
      const questions = questionsForLecture(deck.lectureId)
      expect(questions).toHaveLength(deck.pageCount)
      expect(questions.map((item) => item.page)).toEqual(
        Array.from({ length: deck.pageCount }, (_, index) => index + 1),
      )
      for (const question of questions) {
        expect(question.options.length).toBeGreaterThanOrEqual(3)
        expect(question.options.length).toBeLessThanOrEqual(4)
        const ids = question.options.map((option) => option.id)
        expect(new Set(ids).size).toBe(ids.length)
        expect(new Set(question.options.map((option) => option.text)).size).toBe(question.options.length)
        expect(Array.isArray(question.answers)).toBe(true)
        expect(question.answers.length).toBeGreaterThanOrEqual(1)
        expect(question.answers.length).toBeLessThan(question.options.length)
        for (const id of question.answers) {
          expect(ids).toContain(id)
        }
        expect(question.stem.length).toBeGreaterThan(10)
        expect(question.stem).not.toMatch(VAGUE_STEM)
        expect(question.stem.endsWith('？') || question.stem.endsWith('?')).toBe(true)
        expect(question.explanation.length).toBeGreaterThan(4)
        expect(question.quote.length).toBeGreaterThan(0)
        for (const option of question.options) {
          expect(option.text.length).toBeGreaterThan(1)
          expect(option.text).not.toMatch(STOCK_DISTRACTOR)
        }
        if (question.answers.length > 1) multi += 1
      }
    }
    expect(Object.keys(questionModules)).toHaveLength(21)
    expect(multi).toBeGreaterThan(100)
    expect(questionsForLecture('01')[1].stem).toBe('本课程的办公房间和联系邮箱是哪些？')
    expect(questionsForLecture('01')[2].stem).toBe('本讲要求学生掌握的内容包括哪些？')
    expect(questionsForLecture('03')[42].stem).toBe('HTTP/1.0 打开包含 2 幅 jpg 图像的页面时，需要几次完整的连接过程，这些过程包含几次 TCP 过程和 HTTP 过程，每次完整的连接过程包括哪些步骤？')
    expect(questionsForLecture('08')[1].stem).toBe('TCP 为通信双方的应用进程提供哪些服务？')
    expect(questionsForLecture('08')[2].stem).toContain('可靠传输')
    expect(questionsForLecture('01')[3].stem).toContain('主教材')
    expect(questionsForLecture('01')[1].options.map((option) => option.text).join(' ')).toContain('理科1号楼1808')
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
    expect(screen.getByText(/不定项选择题/)).toBeInTheDocument()
    expect(screen.queryByText(/解析：/)).not.toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: '下一页' }))

    expect(screen.getByText('第 2 / 73 页')).toBeInTheDocument()
    expect(screen.getByText(secondStem)).toBeInTheDocument()
    expect(screen.queryByText(firstStem)).not.toBeInTheDocument()
  })

  it('hides the answer until submit, then grades a multi-select answer and shows the correct set', async () => {
    render(<LectureSlideReader lectureId="01" />)
    await waitFor(() => {
      expect(screen.getByText(questionsForLecture('01')[0].stem)).toBeInTheDocument()
    })
    fireEvent.click(screen.getByRole('button', { name: '下一页' }))

    const question = questionsForLecture('01')[1]
    expect(screen.queryByText(/解析：/)).not.toBeInTheDocument()
    expect(screen.queryByText(/正确答案：/)).not.toBeInTheDocument()
    expect(screen.getAllByRole('checkbox').length).toBe(question.options.length)

    if (question.answers.length > 1) {
      fireEvent.click(screen.getByRole('checkbox', { name: optionLabel(question, question.answers[0]) }))
      fireEvent.click(screen.getByRole('button', { name: '提交本题' }))
      expect(screen.getByText('回答有误')).toBeInTheDocument()
      expect(screen.getByText(/正确答案：/)).toBeInTheDocument()
      return
    }

    for (const id of question.answers) {
      fireEvent.click(screen.getByRole('checkbox', { name: optionLabel(question, id) }))
    }
    fireEvent.click(screen.getByRole('button', { name: '提交本题' }))

    expect(screen.getByText('回答正确')).toBeInTheDocument()
    expect(screen.getByText(/正确答案：/)).toBeInTheDocument()
    expect(screen.getByText(`解析：${question.explanation}`)).toBeInTheDocument()
  })

  it('marks a complete multi-select set correct on a page with more than one answer', async () => {
    const questions = questionsForLecture('01')
    const multi = questions.find((item) => item.answers.length > 1)
    expect(multi).toBeTruthy()
    render(<LectureSlideReader lectureId="01" />)
    await waitFor(() => {
      expect(screen.getByText(questions[0].stem)).toBeInTheDocument()
    })
    for (let page = 1; page < (multi?.page ?? 1); page += 1) {
      fireEvent.click(screen.getByRole('button', { name: '下一页' }))
    }
    expect(screen.getByText(multi!.stem)).toBeInTheDocument()
    for (const id of multi!.answers) {
      fireEvent.click(screen.getByRole('checkbox', { name: optionLabel(multi!, id) }))
    }
    fireEvent.click(screen.getByRole('button', { name: '提交本题' }))
    expect(screen.getByText('回答正确')).toBeInTheDocument()
    expect(screen.getByText(/正确答案：/)).toBeInTheDocument()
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
