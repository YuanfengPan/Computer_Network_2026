export type LayerId =
  | 'intro'
  | 'application'
  | 'transport'
  | 'network'
  | 'link'
  | 'synthesis'

export interface LectureMeta {
  id: string
  path: string
  practicePath: string
  title: string
  shortTitle: string
  courseware: string
  layer: LayerId
}

export const COURSE_NAME = '计算机网络（2026 秋）'

export const LECTURES: LectureMeta[] = [
  {
    id: '01',
    path: '/lectures/01',
    practicePath: '/practice/01',
    title: '第一讲（1）课程介绍',
    shortTitle: '课程介绍',
    courseware: '课程资料/01-课件/第一讲_(1) 课程介绍.pptx',
    layer: 'intro',
  },
  {
    id: '02',
    path: '/lectures/02',
    practicePath: '/practice/02',
    title: '第一讲（2）网络基础知识',
    shortTitle: '网络基础',
    courseware: '课程资料/01-课件/第一讲_(2) 网络基础知识.pptx',
    layer: 'intro',
  },
  {
    id: '03',
    path: '/lectures/03',
    practicePath: '/practice/03',
    title: '第二讲（1）Web 与 HTTP',
    shortTitle: 'Web 与 HTTP',
    courseware: '课程资料/01-课件/第二讲_应用层-(1)Web与HTTP.pptx',
    layer: 'application',
  },
  {
    id: '04',
    path: '/lectures/04',
    practicePath: '/practice/04',
    title: '第二讲（2）DNS 与电子邮件',
    shortTitle: 'DNS 与邮件',
    courseware: '课程资料/01-课件/第二讲_应用层-(2)DNS、电子邮件.pptx',
    layer: 'application',
  },
  {
    id: '05',
    path: '/lectures/05',
    practicePath: '/practice/05',
    title: '第二讲（3）其他应用层协议',
    shortTitle: '其他应用层',
    courseware: '课程资料/01-课件/第二讲_应用层-(3)其他应用层协议.pptx',
    layer: 'application',
  },
  {
    id: '06',
    path: '/lectures/06',
    practicePath: '/practice/06',
    title: 'Tutorial：Socket 编程',
    shortTitle: 'Socket',
    courseware: '课程资料/01-课件/Turorial_1(a)_Socket编程.pptx',
    layer: 'application',
  },
  {
    id: '07',
    path: '/lectures/07',
    practicePath: '/practice/07',
    title: '第三讲（1）基本概念与 UDP',
    shortTitle: 'UDP',
    courseware: '课程资料/01-课件/第三讲_传输层(1)基本概念、UDP.pptx',
    layer: 'transport',
  },
  {
    id: '08',
    path: '/lectures/08',
    practicePath: '/practice/08',
    title: '第三讲（2）可靠传输',
    shortTitle: '可靠传输',
    courseware: '课程资料/01-课件/第三讲_传输层(2)可靠传输.pptx',
    layer: 'transport',
  },
  {
    id: '09',
    path: '/lectures/09',
    practicePath: '/practice/09',
    title: '第三讲（3）连接管理、流量与拥塞控制',
    shortTitle: 'TCP 控制',
    courseware: '课程资料/01-课件/第三讲_传输层(3)连接管理、流量与拥塞控制.pptx',
    layer: 'transport',
  },
  {
    id: '10',
    path: '/lectures/10',
    practicePath: '/practice/10',
    title: '第三讲（4）新型拥塞控制',
    shortTitle: '新型拥塞',
    courseware: '课程资料/01-课件/第三讲_传输层(4)新型拥塞控制.pptx',
    layer: 'transport',
  },
  {
    id: '11',
    path: '/lectures/11',
    practicePath: '/practice/11',
    title: '第三讲（5）新型传输层协议',
    shortTitle: '新型传输',
    courseware: '课程资料/01-课件/第三讲_传输层(5)新型传输层协议.pptx',
    layer: 'transport',
  },
  {
    id: '12',
    path: '/lectures/12',
    practicePath: '/practice/12',
    title: '第四讲（1）基本概念与路由器',
    shortTitle: '路由器',
    courseware: '课程资料/01-课件/第四讲_网络层(1)基本概念、路由器(1).pptx',
    layer: 'network',
  },
  {
    id: '13',
    path: '/lectures/13',
    practicePath: '/practice/13',
    title: '第四讲（2）网络层协议',
    shortTitle: '网络层协议',
    courseware: '课程资料/01-课件/第四讲_网络层(2)协议.pptx',
    layer: 'network',
  },
  {
    id: '14',
    path: '/lectures/14',
    practicePath: '/practice/14',
    title: '第四讲（3）路由技术',
    shortTitle: '路由技术',
    courseware: '课程资料/01-课件/第四讲_网络层(3)路由技术(1).pptx',
    layer: 'network',
  },
  {
    id: '15',
    path: '/lectures/15',
    practicePath: '/practice/15',
    title: '第四讲（4）软件定义网络',
    shortTitle: 'SDN',
    courseware: '课程资料/01-课件/第四讲_网络层(4)软件定义网络.pptx',
    layer: 'network',
  },
  {
    id: '16',
    path: '/lectures/16',
    practicePath: '/practice/16',
    title: '第四讲（5）网络层增强技术',
    shortTitle: '网络层增强',
    courseware: '课程资料/01-课件/第四讲_网络层(5)网络层增强技术(1).pptx',
    layer: 'network',
  },
  {
    id: '17',
    path: '/lectures/17',
    practicePath: '/practice/17',
    title: '第五讲（1）概述、成帧、差错与访问控制',
    shortTitle: '链路概述',
    courseware: '课程资料/01-课件/第五讲_链路层(1)概述、成帧、差错检测、访问控制.pptx',
    layer: 'link',
  },
  {
    id: '18',
    path: '/lectures/18',
    practicePath: '/practice/18',
    title: '第五讲（2）有线局域网',
    shortTitle: '有线局域网',
    courseware: '课程资料/01-课件/第五讲_链路层(2)有线局域网.pptx',
    layer: 'link',
  },
  {
    id: '19',
    path: '/lectures/19',
    practicePath: '/practice/19',
    title: '第五讲（3）无线网络',
    shortTitle: '无线网络',
    courseware: '课程资料/01-课件/第五讲_链路层(3)无线网络.pptx',
    layer: 'link',
  },
  {
    id: '20',
    path: '/lectures/20',
    practicePath: '/practice/20',
    title: '综合例子',
    shortTitle: '综合例子',
    courseware: '课程资料/01-课件/综合例子.pptx',
    layer: 'synthesis',
  },
  {
    id: '21',
    path: '/lectures/21',
    practicePath: '/practice/21',
    title: '考试答题注意事项',
    shortTitle: '答题注意',
    courseware: '课程资料/01-课件/考试答题注意事项.pptx',
    layer: 'synthesis',
  },
]

export const LAYER_LABEL: Record<LayerId, string> = {
  intro: '课程与基础',
  application: '应用层',
  transport: '传输层',
  network: '网络层',
  link: '链路层',
  synthesis: '综合与答题',
}

export function lectureById(id: string): LectureMeta | undefined {
  return LECTURES.find((lecture) => lecture.id === id)
}

export const LAB_PAGES = [
  { path: '/labs', title: '实验总览' },
  { path: '/labs/cmake-git', title: 'CMake 与 Git' },
  { path: '/labs/lab0', title: 'Lab 0' },
  { path: '/labs/socket', title: 'Socket 实验' },
  { path: '/labs/lab1', title: 'Lab 1' },
] as const

export const REVIEW_PAGES = [
  { path: '/review', title: '复习总览' },
  { path: '/review/syllabus', title: '期末大纲' },
  { path: '/review/knowledge', title: '知识清单导读' },
  { path: '/review/exam-skills', title: '答题写法' },
  { path: '/review/2022', title: '2022 考题导读' },
] as const

export const PRACTICE_PAGES = [
  { path: '/practice', title: '练习中心' },
  { path: '/practice/exam', title: '期末模拟卷' },
] as const
