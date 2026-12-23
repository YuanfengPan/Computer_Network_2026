import { useMemo, useState, type ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Breadcrumb, Button, Drawer, FloatButton, Grid, Layout, Menu } from 'antd'
import { MenuOutlined } from '@ant-design/icons'
import { COURSE_NAME, LAB_PAGES, REVIEW_PAGES, lectureById } from '../../app/catalog'
import { NAV_GROUPS, openNavKeys, selectedNavKey } from './nav'

const { Header, Sider, Content } = Layout

function breadcrumbItems(pathname: string) {
  const items: { title: ReactNode }[] = [{ title: <Link to="/">首页</Link> }]
  if (pathname === '/') return items

  const lectureMatch = pathname.match(/^\/lectures\/(\d{2})$/)
  if (lectureMatch) {
    const lecture = lectureById(lectureMatch[1])
    items.push({ title: '讲次' })
    items.push({ title: lecture ? `${lecture.id} ${lecture.title}` : pathname })
    return items
  }

  const practiceMatch = pathname.match(/^\/practice\/(\d{2})$/)
  if (practiceMatch) {
    const lecture = lectureById(practiceMatch[1])
    items.push({ title: <Link to="/practice">练习</Link> })
    items.push({ title: lecture ? `${lecture.id} 练习` : pathname })
    return items
  }

  if (pathname.startsWith('/labs')) {
    items.push({ title: <Link to="/labs">实验</Link> })
    if (pathname !== '/labs') {
      const page = LAB_PAGES.find((item) => item.path === pathname)
      items.push({ title: page?.title ?? pathname })
    }
    return items
  }
  if (pathname.startsWith('/review')) {
    items.push({ title: <Link to="/review">复习</Link> })
    if (pathname !== '/review') {
      const page = REVIEW_PAGES.find((item) => item.path === pathname)
      items.push({ title: page?.title ?? pathname })
    }
    return items
  }
  if (pathname.startsWith('/practice')) {
    items.push({ title: <Link to="/practice">练习</Link> })
    if (pathname === '/practice/exam') items.push({ title: '期末模拟卷' })
    else if (pathname !== '/practice') items.push({ title: pathname })
    return items
  }

  items.push({ title: pathname })
  return items
}

function NavMenu({
  pathname,
  onNavigate,
}: {
  pathname: string
  onNavigate?: () => void
}) {
  return (
    <Menu
      mode="inline"
      selectedKeys={[selectedNavKey(pathname)]}
      defaultOpenKeys={openNavKeys(pathname)}
      items={[
        { key: '/', label: <Link to="/" onClick={onNavigate}>首页</Link> },
        ...NAV_GROUPS.map((group) => ({
          key: group.key,
          label: group.label,
          children: group.children.map((child) => ({
            key: child.key,
            label: (
              <Link to={child.key} onClick={onNavigate}>
                {child.label}
              </Link>
            ),
          })),
        })),
      ]}
      style={{ borderInlineEnd: 0 }}
    />
  )
}

export function AppLayout({ children }: { children: ReactNode }) {
  const location = useLocation()
  const screens = Grid.useBreakpoint()
  const isMobile = screens.md === false
  const [drawerOpen, setDrawerOpen] = useState(false)
  const crumbs = useMemo(() => breadcrumbItems(location.pathname), [location.pathname])

  return (
    <Layout className="course-shell">
      <Header className="course-header">
        {isMobile ? (
          <Button
            type="text"
            icon={<MenuOutlined />}
            aria-label="打开导航"
            onClick={() => setDrawerOpen(true)}
            style={{ color: '#fff' }}
          />
        ) : null}
        <div className="course-header-title">
          <Link to="/">{COURSE_NAME}</Link>
        </div>
      </Header>
      <Layout>
        {isMobile ? (
          <Drawer
            title="课程导航"
            placement="left"
            open={drawerOpen}
            onClose={() => setDrawerOpen(false)}
            size={300}
          >
            <NavMenu pathname={location.pathname} onNavigate={() => setDrawerOpen(false)} />
          </Drawer>
        ) : (
          <Sider width={248} className="course-sider" theme="light">
            <NavMenu pathname={location.pathname} />
          </Sider>
        )}
        <Content className="course-content">
          <Breadcrumb items={crumbs} style={{ marginBottom: 16 }} />
          {children}
        </Content>
      </Layout>
      <FloatButton.BackTop />
    </Layout>
  )
}
