import { Alert, Collapse, Descriptions, List, Typography } from 'antd'
import { CMakeBuildDemo } from './demos/CMakeBuildDemo'
import { GitMergeDemo } from './demos/GitMergeDemo'
import { LabChrome } from './LabChrome'

const { Paragraph } = Typography

export default function CmakeGitPage() {
  return (
    <LabChrome
      title="CMake 与 Git"
      courseware="课程资料/02-实验/Tutorial_1_CMAKE与Git.pptx"
      extraLinks={[
        { to: '/labs/lab0', label: '接着做 Lab 0' },
        { to: '/labs', label: '返回实验总览' },
      ]}
    >
      <Paragraph>
        这份 Tutorial 不单列成讲，放在实验区。它说明如何用 CMake 组织 C/C++
        工程，以及如何用 Git 保存版本、同步 GitHub、开分支再合并。下面两段动画可以播放、暂停、单步和重置。
      </Paragraph>

      <Typography.Title level={3}>make 与 Makefile</Typography.Title>
      <Paragraph>
        make 用来组织多文件项目。源文件改动后，它只重新生成依赖这份改动的目标。Makefile
        列出要生成的文件（targets）、依赖（dependencies）和构建命令。小程序可以只有一个源文件；较大的程序应拆成多个文件，便于改进、复用目标文件，并让多人协作。
      </Paragraph>
      <Paragraph>
        课件例子：hello.cpp 实现 say_hello()，先编译成 hello.o；main.cpp 编译成
        main.o；再把两个目标文件链接成可执行文件 hello。
      </Paragraph>
      <pre className="lab-pre">{`g++ -c -o hello.o hello.cpp
g++ -c -o main.o main.cpp
g++ -o hello main.o hello.o`}</pre>

      <Typography.Title level={3}>CMake</Typography.Title>
      <Paragraph>
        CMake 是跨平台的上层构建工具。日常只要两步：写 CMakeLists.txt，再运行 cmake。它可以根据
        CMakeLists 生成 Makefile 或其他后端文件，避免手写更底层的配置。
      </Paragraph>
      <Descriptions
        bordered
        size="small"
        column={1}
        items={[
          { key: 's', label: '-S', children: '指定源码目录。不加时默认当前路径，也可以省略 -S。' },
          { key: 'b', label: '-B', children: '指定 build 目录。不加时默认当前路径。' },
          {
            key: 'g',
            label: '-G',
            children: '指定生成器。Linux 上不加时通常默认 Unix Makefiles。Lab 0 使用 Ninja。',
          },
          {
            key: 'build',
            label: '编译',
            children: 'Unix Makefiles 可在 build/ 里调用 make。更通用的是 cmake --build <path-to-build>。',
          },
        ]}
      />
      <Alert
        type="info"
        showIcon
        title="Ninja"
        description='Lab 0 让运行 cmake .. -G "Ninja"，而不是 Unix Makefiles。Ninja 与 make 一样可作为 cmake 后端。课件写明：理论上两者编译结果没有区别，Ninja 的最大优点是性能。'
      />
      <CMakeBuildDemo />

      <Typography.Title level={3}>Docker</Typography.Title>
      <Paragraph>
        课程不要求掌握 Docker 用法，只需按文档了解如何配置。今年后续有 xlab，Docker
        不是必须。Tutorial 仍列出 docker ps、docker exec、docker run 和 --help，供查阅。
      </Paragraph>

      <Typography.Title level={3}>Git 与 GitHub</Typography.Title>
      <Paragraph>
        Git 是分布式版本控制系统。GitHub 用 Git 托管代码。完成本次 Lab 严格说可以不用
        Git，但课程强烈建议用它管理项目。辅导只讲两件事：基本版本管理，以及分支与合并。
      </Paragraph>
      <List
        bordered
        header="基本版本管理"
        dataSource={[
          '先在 GitHub 上创建一个空仓库。',
          '工作区有改动后，把更改加入暂存，对应 git add。',
          '填写说明并提交，对应 git commit -m。本地版本向前推进，GitHub 上的版本要等 push 才会更新。',
          'fetch、pull、push 负责本地和 GitHub 的同步。push 把本地新版本送到远端；fetch 取回远端更新但不立刻改工作区；pull 取回并合并到当前分支。',
          '若本地 A 已 push，本地 B 仍停在旧版本，B 需要先同步再提交，否则后一次 push 会失败。',
        ]}
        renderItem={(item) => <List.Item>{item}</List.Item>}
      />
      <GitMergeDemo />
      <Collapse
        items={[
          {
            key: 'cmds',
            label: '其他常用指令',
            children: (
              <List
                dataSource={[
                  'git log：查看 commit 历史',
                  'git status：查看当前工作区状态',
                  'git reset --soft HEAD^：回退到上个 commit',
                  'git reset --hard HEAD^：回退到上个 commit，并撤销工作区里基于上个版本的修改',
                ]}
                renderItem={(item) => <List.Item>{item}</List.Item>}
              />
            ),
          },
        ]}
      />
    </LabChrome>
  )
}
