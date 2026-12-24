export interface SlideDeck {
  lectureId: string
  pageCount: number
  courseware: string
}

/** Page counts come from the read-only pptx decks in 课程资料/01-课件. */
export const SLIDE_DECKS: Record<string, SlideDeck> = {
  '01': { lectureId: '01', pageCount: 73, courseware: '课程资料/01-课件/第一讲_(1) 课程介绍.pptx' },
  '02': { lectureId: '02', pageCount: 110, courseware: '课程资料/01-课件/第一讲_(2) 网络基础知识.pptx' },
  '03': { lectureId: '03', pageCount: 76, courseware: '课程资料/01-课件/第二讲_应用层-(1)Web与HTTP.pptx' },
  '04': { lectureId: '04', pageCount: 70, courseware: '课程资料/01-课件/第二讲_应用层-(2)DNS、电子邮件.pptx' },
  '05': { lectureId: '05', pageCount: 89, courseware: '课程资料/01-课件/第二讲_应用层-(3)其他应用层协议.pptx' },
  '06': { lectureId: '06', pageCount: 35, courseware: '课程资料/01-课件/Turorial_1(a)_Socket编程.pptx' },
  '07': { lectureId: '07', pageCount: 29, courseware: '课程资料/01-课件/第三讲_传输层(1)基本概念、UDP.pptx' },
  '08': { lectureId: '08', pageCount: 96, courseware: '课程资料/01-课件/第三讲_传输层(2)可靠传输.pptx' },
  '09': { lectureId: '09', pageCount: 69, courseware: '课程资料/01-课件/第三讲_传输层(3)连接管理、流量与拥塞控制.pptx' },
  '10': { lectureId: '10', pageCount: 55, courseware: '课程资料/01-课件/第三讲_传输层(4)新型拥塞控制.pptx' },
  '11': { lectureId: '11', pageCount: 37, courseware: '课程资料/01-课件/第三讲_传输层(5)新型传输层协议.pptx' },
  '12': { lectureId: '12', pageCount: 40, courseware: '课程资料/01-课件/第四讲_网络层(1)基本概念、路由器(1).pptx' },
  '13': { lectureId: '13', pageCount: 55, courseware: '课程资料/01-课件/第四讲_网络层(2)协议.pptx' },
  '14': { lectureId: '14', pageCount: 87, courseware: '课程资料/01-课件/第四讲_网络层(3)路由技术(1).pptx' },
  '15': { lectureId: '15', pageCount: 40, courseware: '课程资料/01-课件/第四讲_网络层(4)软件定义网络.pptx' },
  '16': { lectureId: '16', pageCount: 72, courseware: '课程资料/01-课件/第四讲_网络层(5)网络层增强技术(1).pptx' },
  '17': { lectureId: '17', pageCount: 115, courseware: '课程资料/01-课件/第五讲_链路层(1)概述、成帧、差错检测、访问控制.pptx' },
  '18': { lectureId: '18', pageCount: 89, courseware: '课程资料/01-课件/第五讲_链路层(2)有线局域网.pptx' },
  '19': { lectureId: '19', pageCount: 79, courseware: '课程资料/01-课件/第五讲_链路层(3)无线网络.pptx' },
  '20': { lectureId: '20', pageCount: 8, courseware: '课程资料/01-课件/综合例子.pptx' },
  '21': { lectureId: '21', pageCount: 11, courseware: '课程资料/01-课件/考试答题注意事项.pptx' },
}

export function slideDeck(lectureId: string): SlideDeck | undefined {
  return SLIDE_DECKS[lectureId]
}

export function slideImageSrc(lectureId: string, page: number): string {
  const file = page < 100 ? String(page).padStart(2, '0') : String(page)
  return `${import.meta.env.BASE_URL}slides/l${lectureId}/page-${file}.jpg`
}
