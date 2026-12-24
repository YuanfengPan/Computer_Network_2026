export interface SlideQuestion {
  page: number
  stem: string
  options: { id: string; text: string }[]
  answer: string
  explanation: string
  /** Text quoted from this slide; used to keep the question tied to the page. */
  quote: string
}
