import { LAB_PAGES, LECTURES, LAYER_LABEL, REVIEW_PAGES, type LayerId } from '../../app/catalog'

export interface NavLeaf {
  key: string
  label: string
}

export interface NavGroup {
  key: string
  label: string
  children: NavLeaf[]
}

const LAYER_ORDER: LayerId[] = ['intro', 'application', 'transport', 'network', 'link', 'synthesis']

export const NAV_GROUPS: NavGroup[] = [
  {
    key: 'lectures',
    label: '讲次',
    children: LECTURES.map((lecture) => ({
      key: lecture.path,
      label: `${lecture.id} ${lecture.shortTitle}`,
    })),
  },
  {
    key: 'labs',
    label: '实验',
    children: LAB_PAGES.map((page) => ({ key: page.path, label: page.title })),
  },
  {
    key: 'review',
    label: '复习',
    children: REVIEW_PAGES.map((page) => ({ key: page.path, label: page.title })),
  },
  {
    key: 'practice',
    label: '练习',
    children: [
      { key: '/practice', label: '练习中心' },
      ...LECTURES.map((lecture) => ({
        key: lecture.practicePath,
        label: `${lecture.id} 练习`,
      })),
      { key: '/practice/exam', label: '期末模拟卷' },
    ],
  },
]

export const LAYER_NAV = LAYER_ORDER.map((layer) => ({
  key: layer,
  label: LAYER_LABEL[layer],
  lectures: LECTURES.filter((lecture) => lecture.layer === layer),
}))

export function selectedNavKey(pathname: string): string {
  if (pathname === '/') return '/'
  return pathname
}

export function openNavKeys(pathname: string): string[] {
  if (pathname.startsWith('/lectures')) return ['lectures']
  if (pathname.startsWith('/labs')) return ['labs']
  if (pathname.startsWith('/review')) return ['review']
  if (pathname.startsWith('/practice')) return ['practice']
  return []
}
