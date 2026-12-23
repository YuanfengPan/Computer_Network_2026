export const GIT_INTERVAL_MS = 1400

export interface GitCommitNode {
  id: string
  label: string
  x: number
  y: number
}

export interface GitStepView {
  id: string
  caption: string
  event: string
  visible: string[]
  mainAt: string
  goodbyeAt: string | null
  head: 'main' | 'goodbye'
  fileLines: string[]
  merging: boolean
  conflict: boolean
  merged: boolean
}

const HELLO_WORLD = [
  '#include <iostream>',
  '',
  'void say_hello() {',
  '    std::cout << "Hello World" << std::endl;',
  '}',
  '',
  'int main() {',
  '    say_hello();',
  '    return 0;',
  '}',
]

const HELLO_BANG = [
  '#include <iostream>',
  '',
  'void say_hello() {',
  '    std::cout << "Hello World !" << std::endl;',
  '}',
  '',
  'int main() {',
  '    say_hello();',
  '    return 0;',
  '}',
]

const HELLO_GOODBYE = [
  '#include <iostream>',
  '',
  'void say_hello() {',
  '    std::cout << "Hello World" << std::endl;',
  '}',
  '',
  'void say_goodbye() {',
  '    std::cout << "Goodbye Deadline" << std::endl;',
  '}',
  '',
  'int main() {',
  '    say_hello();',
  '    return 0;',
  '}',
]

const HELLO_MERGED = [
  '#include <iostream>',
  '',
  'void say_hello() {',
  '    std::cout << "Hello World !" << std::endl;',
  '}',
  '',
  'void say_goodbye() {',
  '    std::cout << "Goodbye Deadline" << std::endl;',
  '}',
  '',
  'int main() {',
  '    say_hello();',
  '    return 0;',
  '}',
]

const HELLO_CONFLICT = [
  'void say_hello() {',
  '<<<<<<< HEAD',
  '    std::cout << "Hello World !" << std::endl;',
  '=======',
  '    std::cout << "Hello World ?" << std::endl;',
  '>>>>>>> goodbye',
  '}',
]

export const GIT_NODES: GitCommitNode[] = [
  { id: 'hello', label: 'hello update', x: 78, y: 168 },
  { id: 'goodbye', label: 'goodbye update', x: 248, y: 78 },
  { id: 'bang', label: 'added !', x: 248, y: 248 },
  { id: 'merge', label: '合并提交', x: 400, y: 168 },
]

export function buildGitSteps(conflict: boolean): GitStepView[] {
  const goodbyeLines = conflict
    ? [
        '#include <iostream>',
        '',
        'void say_hello() {',
        '    std::cout << "Hello World ?" << std::endl;',
        '}',
        '',
        'void say_goodbye() {',
        '    std::cout << "Goodbye Deadline" << std::endl;',
        '}',
        '',
        'int main() {',
        '    say_hello();',
        '    return 0;',
        '}',
      ]
    : HELLO_GOODBYE

  const steps: GitStepView[] = [
    {
      id: 'base',
      caption: '示例仓库当前在 main。最近一次提交是 hello update，hello.cpp 输出 Hello World。',
      event: '停在 hello update，分支是 main',
      visible: ['hello'],
      mainAt: 'hello',
      goodbyeAt: null,
      head: 'main',
      fileLines: HELLO_WORLD,
      merging: false,
      conflict: false,
      merged: false,
    },
    {
      id: 'branch',
      caption: '新建 goodbye 分支。新分支和 main 可以从同一提交分开工作，互不影响。',
      event: '创建 goodbye 分支',
      visible: ['hello'],
      mainAt: 'hello',
      goodbyeAt: 'hello',
      head: 'goodbye',
      fileLines: HELLO_WORLD,
      merging: false,
      conflict: false,
      merged: false,
    },
    {
      id: 'goodbye-commit',
      caption: conflict
        ? '在 goodbye 上提交：加入 say_goodbye，并把输出改成 Hello World ?。'
        : '在 goodbye 上提交 goodbye update：加入 say_goodbye，输出仍是 Hello World。',
      event: conflict ? 'goodbye 改了同一行输出并加入 say_goodbye' : 'goodbye update：加入 say_goodbye',
      visible: ['hello', 'goodbye'],
      mainAt: 'hello',
      goodbyeAt: 'goodbye',
      head: 'goodbye',
      fileLines: goodbyeLines,
      merging: false,
      conflict: false,
      merged: false,
    },
    {
      id: 'main-commit',
      caption: '回到 main，提交 added !，把输出改成 Hello World !。goodbye 仍停在自己的提交上。',
      event: 'main 上提交 added !',
      visible: ['hello', 'goodbye', 'bang'],
      mainAt: 'bang',
      goodbyeAt: 'goodbye',
      head: 'main',
      fileLines: HELLO_BANG,
      merging: false,
      conflict: false,
      merged: false,
    },
    {
      id: 'merge-start',
      caption: '在 main 上执行 git merge goodbye。Git 开始把 goodbye 的提交并进 main。',
      event: '开始 git merge goodbye',
      visible: ['hello', 'goodbye', 'bang'],
      mainAt: 'bang',
      goodbyeAt: 'goodbye',
      head: 'main',
      fileLines: HELLO_BANG,
      merging: true,
      conflict: false,
      merged: false,
    },
  ]

  if (conflict) {
    steps.push({
      id: 'conflict',
      caption:
        '两边改了同一行，合并停住。需要决定保留 main 的代码、分支的新代码，或二者混用。合并提交还没有生成。',
      event: '合并冲突，等待选择保留内容',
      visible: ['hello', 'goodbye', 'bang'],
      mainAt: 'bang',
      goodbyeAt: 'goodbye',
      head: 'main',
      fileLines: HELLO_CONFLICT,
      merging: true,
      conflict: true,
      merged: false,
    })
    steps.push({
      id: 'resolved',
      caption:
        '解决冲突后提交。一般合并会创建一个新 commit。合并结果同时留下 Hello World ! 和 say_goodbye。',
      event: "解决冲突并提交 Merge branch 'goodbye'",
      visible: ['hello', 'goodbye', 'bang', 'merge'],
      mainAt: 'merge',
      goodbyeAt: 'goodbye',
      head: 'main',
      fileLines: HELLO_MERGED,
      merging: false,
      conflict: false,
      merged: true,
    })
    return steps
  }

  steps.push({
    id: 'merged',
    caption:
      "两边改动不重叠，合并成功并生成 Merge branch 'goodbye'。hello.cpp 同时有 Hello World ! 和 say_goodbye。确认不再需要后可以删除 goodbye 分支。",
    event: "Merge branch 'goodbye'，main 指向合并提交",
    visible: ['hello', 'goodbye', 'bang', 'merge'],
    mainAt: 'merge',
    goodbyeAt: 'goodbye',
    head: 'main',
    fileLines: HELLO_MERGED,
    merging: false,
    conflict: false,
    merged: true,
  })

  return steps
}
