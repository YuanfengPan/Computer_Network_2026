import { Alert, Collapse, List, Steps, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { LabChrome } from './LabChrome'

const { Paragraph } = Typography

const HELLO = [
  {
    key: 'hello0',
    label: 'hello0：单文件可执行程序',
    cmake: `cmake_minimum_required(VERSION 3.10)
project(Hello)
add_executable(hello main.cpp)`,
    note: '一个 main.cpp。say_hello 写在同一文件里。运行后输出 Hello World。',
  },
  {
    key: 'hello1',
    label: 'hello1：两个源文件，头文件用相对路径',
    cmake: `add_executable(hello
    src/main.cpp
    src/hello.cpp
)`,
    note: '没有加入头文件搜索目录，所以源文件写 ../include/hello.hpp。',
  },
  {
    key: 'hello2',
    label: 'hello2：加入 include 搜索路径',
    cmake: `add_executable(hello
    src/main.cpp
    src/hello.cpp
)
target_include_directories(hello PRIVATE include)`,
    note: '编译 hello 时在 include/ 中搜索头文件。源文件改为 #include "hello.hpp"。',
  },
  {
    key: 'hello3',
    label: 'hello3：先编译库，再链接',
    cmake: `add_library(hello_lib src/hello.cpp)
target_include_directories(hello_lib PUBLIC include)
add_executable(hello src/main.cpp)
target_link_libraries(hello PRIVATE hello_lib)`,
    note: 'PUBLIC 让编译 hello_lib 时能找到头文件，也让依赖它的 hello 能从同一目录搜索。',
  },
]

export default function Lab0Page() {
  return (
    <LabChrome
      title="Lab 0"
      courseware="课程资料/02-实验/Lab0-1.zip；Tutorial_1_CMAKE与Git.pptx"
      extraLinks={[
        { to: '/labs/cmake-git', label: 'CMake 与 Git 辅导' },
        { to: '/labs/socket', label: '下一页：Socket 实验' },
        { to: '/labs', label: '返回实验总览' },
      ]}
    >
      <Alert
        type="info"
        showIcon
        title="Lab 0 不计分"
        description="Tutorial 写明：Lab 0 不计入分数，仍希望大家做一做。完成大约需要 5 分钟。具体任务要求放在课程实践主页。今年会有 xlab，通常不必在本地配置 Docker。"
      />
      <Paragraph>
        压缩包里有 cmake_learn 的 hello0 到 hello3、git_learn/example 示例仓库，以及同一份
        Tutorial 幻灯片。构建命令是进入各工程的 build 目录后运行 cmake .. -G "Ninja"。CMake
        从配置到生成可执行文件的过程，可以在{' '}
        <Link to="/labs/cmake-git">CMake 与 Git</Link> 页单步观看。
      </Paragraph>
      <Steps
        direction="vertical"
        size="small"
        current={-1}
        items={[
          { title: '解压 Lab0-1.zip', description: '得到 cmake_learn、git_learn 和 Tutorial。' },
          { title: '按 hello0 到 hello3 配置', description: '每个工程单独建 build 目录。' },
          { title: 'cmake .. -G "Ninja"', description: '生成 Ninja 构建文件。' },
          { title: '编译并运行 hello', description: '四个工程运行后都应输出 Hello World。' },
          { title: '查看示例 Git 仓库', description: '对照提交历史和最后一次分支合并。' },
        ]}
      />
      <Collapse
        accordion
        items={HELLO.map((item) => ({
          key: item.key,
          label: item.label,
          children: (
            <>
              <Paragraph>{item.note}</Paragraph>
              <pre className="lab-pre">{item.cmake}</pre>
            </>
          ),
        }))}
      />
      <Typography.Title level={3}>示例 Git 仓库</Typography.Title>
      <Paragraph>
        git_learn/example 的 README 内容是 # blank_example。hello.cpp 在合并后同时包含
        say_hello 和 say_goodbye。提交顺序如下，最后一次是合并 goodbye 分支。分支怎么分开再合回去，可在辅导页打开合并动画。
      </Paragraph>
      <List
        bordered
        dataSource={[
          'first commit：只有 README.md',
          'hello update：加入 hello.cpp，输出 Hello World',
          'goodbye update：在 goodbye 分支加入 say_goodbye',
          'added !：在 main 上把输出改成 Hello World !',
          "Merge branch 'goodbye'：合并后同时保留感叹号和 say_goodbye",
        ]}
        renderItem={(item, index) => (
          <List.Item>
            {index + 1}. {item}
          </List.Item>
        )}
      />
      <Paragraph type="secondary">
        当前压缩包没有单独的 myFTP 实现文件。Lab 1 的任务说明在 Tutorial 中，具体文档指向课程实践主页。
      </Paragraph>
    </LabChrome>
  )
}
