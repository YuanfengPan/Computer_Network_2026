export interface SlideQuestion {
  page: number
  stem: string
  options: { id: string; text: string }[]
  /** One or more correct option ids. A single id is allowed when the page supports only one. */
  answers: string[]
  explanation: string
  /** Text quoted from this slide; used to keep the question tied to the page. */
  quote: string
}
