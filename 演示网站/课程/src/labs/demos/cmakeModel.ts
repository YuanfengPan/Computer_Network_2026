export type CmakeProjectId = 'hello0' | 'hello1' | 'hello2' | 'hello3'
export type CmakeGenerator = 'Ninja' | 'Unix Makefiles'

export interface CmakeProject {
  id: CmakeProjectId
  title: string
  sources: string[]
  includeNote: string
  usesLibrary: boolean
  needsSearchPath: boolean
}

export interface CmakeStepView {
  id: string
  caption: string
  event: string
  stage: number
  failed: boolean
  generated: string[]
  built: string[]
  runnable: boolean
}

export const CMAKE_PROJECTS: Record<CmakeProjectId, CmakeProject> = {
  hello0: {
    id: 'hello0',
    title: 'hello0 单文件可执行程序',
    sources: ['CMakeLists.txt', 'main.cpp'],
    includeNote: 'say_hello 写在 main.cpp 里，没有单独头文件。',
    usesLibrary: false,
    needsSearchPath: false,
  },
  hello1: {
    id: 'hello1',
    title: 'hello1 多源文件，头文件用相对路径',
    sources: ['CMakeLists.txt', 'src/main.cpp', 'src/hello.cpp', 'include/hello.hpp'],
    includeNote: 'CMakeLists 没有加入 include 目录，源文件写 ../include/hello.hpp。',
    usesLibrary: false,
    needsSearchPath: false,
  },
  hello2: {
    id: 'hello2',
    title: 'hello2 加入头文件搜索路径',
    sources: ['CMakeLists.txt', 'src/main.cpp', 'src/hello.cpp', 'include/hello.hpp'],
    includeNote: 'target_include_directories(hello PRIVATE include) 之后，源文件写 #include "hello.hpp"。',
    usesLibrary: false,
    needsSearchPath: true,
  },
  hello3: {
    id: 'hello3',
    title: 'hello3 先编译库再链接',
    sources: ['CMakeLists.txt', 'src/main.cpp', 'src/hello.cpp', 'include/hello.hpp'],
    includeNote: 'hello_lib 用 PUBLIC 的 include 目录，依赖它的 hello 也能搜到头文件。',
    usesLibrary: true,
    needsSearchPath: true,
  },
}

export const CMAKE_INTERVAL_MS = 1400

export function generatorFile(generator: CmakeGenerator): string {
  return generator === 'Ninja' ? 'build.ninja' : 'Makefile'
}

export function cmakeCommand(generator: CmakeGenerator, outOfSource: boolean): string {
  if (outOfSource) {
    return generator === 'Ninja' ? 'cmake .. -G "Ninja"' : 'cmake .. -G "Unix Makefiles"'
  }
  return generator === 'Ninja'
    ? 'cmake -S . -B build -G "Ninja"'
    : 'cmake -S . -B build -G "Unix Makefiles"'
}

export function buildCommand(generator: CmakeGenerator, outOfSource: boolean): string {
  if (generator === 'Ninja') {
    return outOfSource ? 'ninja' : 'cmake --build build'
  }
  return outOfSource ? 'make' : 'cmake --build build'
}

export function buildCmakeSteps(
  projectId: CmakeProjectId,
  generator: CmakeGenerator,
  outOfSource: boolean,
  missingHeaderPath: boolean,
): CmakeStepView[] {
  const project = CMAKE_PROJECTS[projectId]
  const genFile = generatorFile(generator)
  const configure = cmakeCommand(generator, outOfSource)
  const build = buildCommand(generator, outOfSource)
  const fail = missingHeaderPath && project.needsSearchPath

  const compileBuilt = project.usesLibrary
    ? ['hello_lib（由 src/hello.cpp 得到）', 'main 的目标文件']
    : project.id === 'hello0'
      ? ['main.cpp 的目标文件']
      : ['src/main.cpp 的目标文件', 'src/hello.cpp 的目标文件']

  const steps: CmakeStepView[] = [
    {
      id: 'ready',
      caption: `源码目录是 ${project.id}。${project.includeNote} 构建目录还是空的。`,
      event: `打开 ${project.id}，看到 CMakeLists.txt 和源文件`,
      stage: 0,
      failed: false,
      generated: [],
      built: [],
      runnable: false,
    },
    {
      id: 'read',
      caption: `运行 ${configure}。CMake 读取 CMakeLists.txt，确认要生成的目标。`,
      event: `CMake 读取 CMakeLists.txt`,
      stage: 1,
      failed: false,
      generated: [],
      built: [],
      runnable: false,
    },
    {
      id: 'generate',
      caption: `CMake 在构建目录写出 ${genFile}。${
        generator === 'Ninja'
          ? 'Lab 0 使用 Ninja；它和 make 一样可作为后端，课件写明编译结果理论上没有区别，优点是性能。'
          : '若生成 Unix Makefiles，接下来在构建目录调用 make。更通用的写法是 cmake --build。'
      }`,
      event: `生成 ${genFile}`,
      stage: 2,
      failed: false,
      generated: [genFile, 'CMakeCache.txt'],
      built: [],
      runnable: false,
    },
  ]

  if (fail) {
    steps.push({
      id: 'fail',
      caption: `运行 ${build} 时编译失败：源文件写的是 #include "hello.hpp"，但头文件搜索路径里没有 include/。可执行文件没有生成。`,
      event: '编译失败，找不到 hello.hpp',
      stage: 3,
      failed: true,
      generated: [genFile, 'CMakeCache.txt'],
      built: [],
      runnable: false,
    })
    return steps
  }

  steps.push({
    id: 'compile',
    caption: project.usesLibrary
      ? `运行 ${build}。先按 add_library 编译 hello_lib，再编译 src/main.cpp。`
      : `运行 ${build}。按 add_executable 编译列出的源文件。`,
    event: project.usesLibrary ? '编译库 hello_lib 和 main.cpp' : '编译源文件',
    stage: 3,
    failed: false,
    generated: [genFile, 'CMakeCache.txt'],
    built: compileBuilt,
    runnable: false,
  })

  steps.push({
    id: 'link',
    caption: project.usesLibrary
      ? '链接器把 main 的目标文件和 hello_lib 合成可执行文件 hello。'
      : '链接器把目标文件合成可执行文件 hello。',
    event: '链接得到 hello',
    stage: 4,
    failed: false,
    generated: [genFile, 'CMakeCache.txt'],
    built: [...compileBuilt, 'hello'],
    runnable: true,
  })

  steps.push({
    id: 'run',
    caption: '运行 ./hello，程序输出 Hello World。构建过程结束。',
    event: '运行 hello，输出 Hello World',
    stage: 5,
    failed: false,
    generated: [genFile, 'CMakeCache.txt'],
    built: [...compileBuilt, 'hello'],
    runnable: true,
  })

  return steps
}
