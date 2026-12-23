import type { Question } from '../../shared'

const source = {
  file: '课程资料/01-课件/Turorial_1(a)_Socket编程.pptx',
}

export const questions06: Question[] = [
  {
    id: 'l06-q1',
    lectureId: '06',
    kind: 'term',
    stem: '名词解释：Socket（套接字）。按课件口径，用一句话写出它是什么接口。',
    accepted: [
      '程序间调用网络发送/接收数据的接口',
      '程序间调用网络发送和接收数据的接口',
      '应用程序调用网络发送和接收数据的接口',
      '应用程序收发网络数据的接口',
      '进程调用网络发送接收数据的接口',
    ],
    explanation:
      '课件第 2 页写明：Socket（套接字）是程序间调用网络发送/接收数据的接口。它位于应用程序和操作系统控制的传输服务之间。',
    source: { ...source, pages: '第 2 页' },
    examTag: '重点',
  },
  {
    id: 'l06-q2',
    lectureId: '06',
    kind: 'single',
    stem: '按课件，客户程序通常要不要调用 bind？',
    options: [
      { id: 'A', text: '必须 bind 到熟知端口，否则不能发送' },
      { id: 'B', text: '通常不需要，操作系统会分配端口' },
      { id: 'C', text: '只有 TCP 客户必须 bind，UDP 客户不必' },
      { id: 'D', text: '客户和服务器都必须先 listen 再 bind' },
    ],
    answer: 'B',
    explanation:
      '第 9 页：bind 通常在服务器端调用。客户程序不需要调用 bind，操作系统将为其在 1024～50000 之间分配一个端口号。第 20 页也写明 sendto 会自动给套接字分配端口。',
    source: { ...source, pages: '第 9、20 页' },
    examTag: '重点',
  },
  {
    id: 'l06-q3',
    lectureId: '06',
    kind: 'truefalse',
    stem: '判断并改错：只要知道进程所在主机的地址，就能唯一标识这个通信进程。',
    answer: false,
    acceptedCorrections: [
      '不能只用主机地址，还要加上端口号',
      '同一主机上有许多进程，要用端口号区分',
      '进程标识包括主机地址和端口号',
      '主机地址加端口号才能标识进程',
    ],
    explanation:
      '第 7 页：不能只用主机地址标识进程，因为同一主机上可能运行许多进程。端口号用来区分同一主机上的不同进程，进程标识是主机地址加端口号。',
    source: { ...source, pages: '第 7 页' },
    examTag: '重点',
  },
  {
    id: 'l06-q4',
    lectureId: '06',
    kind: 'order',
    stem: '把 TCP 回音服务器从创建套接字到取出第一个客户连接的调用排成正确顺序。',
    steps: [
      { id: 'accept', text: 'accept：从已完成连接队列取出一个客户' },
      { id: 'socket', text: 'socket：创建 TCP 套接字' },
      { id: 'listen', text: 'listen：变为被动套接字并开始监听' },
      { id: 'bind', text: 'bind：绑定本地地址和端口' },
    ],
    answer: ['socket', 'bind', 'listen', 'accept'],
    explanation:
      '第 27、28 页的 TCP 服务器流程是 socket、bind、listen，然后在循环中 accept。第 33 页再次比较：bind 声明占用端口，listen 进入监听，accept 取出连接并分配新描述符。',
    source: { ...source, pages: '第 27、28、33 页' },
    examTag: '重点',
  },
  {
    id: 'l06-q5',
    lectureId: '06',
    kind: 'diagram',
    stem: '先把演示切换到“TCP 回音 / 正常监听”，播放或单步到 accept 已经返回、画面状态为 l06-tcp-accept-returned。此时回音数据应在哪个描述符上读写？',
    boundState: 'l06-tcp-accept-returned',
    explanation:
      '第 26、28 页：accept 返回用来和该客户交换数据的临时套接字描述符。样例里 listenfd 继续监听，connfd 才用于 str_echo。第 33 页：accept 为该连接分配新的描述符，监听端口保持不变。',
    source: { ...source, pages: '第 26、28、33 页' },
    examTag: '重点',
    inner: {
      id: 'l06-q5-inner',
      lectureId: '06',
      kind: 'single',
      stem: 'accept 返回之后，服务器用哪个描述符和这个客户交换回音数据？',
      options: [
        { id: 'A', text: '继续使用 listenfd，因为它保存了客户地址' },
        { id: 'B', text: '使用 accept 返回的新连接描述符 connfd' },
        { id: 'C', text: '关闭 listenfd 之后改用客户的描述符' },
        { id: 'D', text: '改用 UDP 的 recvfrom，不再使用 TCP 描述符' },
      ],
      answer: 'B',
      explanation: '回音在连接描述符上 read/write。',
      source: { ...source, pages: '第 28、29 页' },
    },
  },
  {
    id: 'l06-q6',
    lectureId: '06',
    kind: 'diagram',
    stem: '先把演示切换到“UDP 回音 / 服务器不 bind”，走到状态 l06-udp-no-socket。根据这一刻的画面作答。',
    boundState: 'l06-udp-no-socket',
    explanation:
      '第 9、18 页：服务器要 bind 到指定端口，样例端口是 8000。客户 sendto 把数据发往这个端口。若服务器没有 bind 到 8000，发往 8000 的数据报找不到对应套接字，服务器仍阻塞在自己的 recvfrom 上。',
    source: { ...source, pages: '第 9、17、18 页' },
    examTag: '重点',
    inner: {
      id: 'l06-q6-inner',
      lectureId: '06',
      kind: 'single',
      stem: '客户已经把 “hello” 发往端口 8000。这一刻服务器为什么收不到？',
      options: [
        { id: 'A', text: 'UDP 必须先 listen，服务器还没 listen' },
        { id: 'B', text: '服务器套接字没有绑定 8000，报文被丢弃，recvfrom 仍在等待' },
        { id: 'C', text: '客户没有调用 connect，所以 sendto 不会把报文送出' },
        { id: 'D', text: '服务器已经收到数据，只是还没有 sendto 回送' },
      ],
      answer: 'B',
      explanation: '未绑定 8000 时，发往 8000 的 UDP 报文不能交付给该服务器套接字。',
      source: { ...source, pages: '第 9、18 页' },
    },
  },
  {
    id: 'l06-q7',
    lectureId: '06',
    kind: 'diagram',
    stem: '保持“TCP 回音 / 正常监听”，把演示停在服务器阻塞于 accept、客户尚未 connect 的状态 l06-tcp-accept-blocked。',
    boundState: 'l06-tcp-accept-blocked',
    explanation:
      '第 23、26、27 页：listen 之后服务器在监听套接字上等待。accept 从已建立连接的队列中取出客户；队列为空时，样例服务器阻塞在 accept。',
    source: { ...source, pages: '第 23、26、27 页' },
    examTag: '重点',
    inner: {
      id: 'l06-q7-inner',
      lectureId: '06',
      kind: 'fill',
      stem: '这一刻服务器阻塞在哪一个调用上？只填调用名。',
      accepted: ['accept', 'accept()', 'accept（）'],
      explanation: '画面上服务器的当前调用是 accept()，状态为阻塞等待。',
      source: { ...source, pages: '第 26、27 页' },
    },
  },
  {
    id: 'l06-q8',
    lectureId: '06',
    kind: 'short',
    stem: '结合课件和 TCP 演示：accept 返回之后，监听描述符和连接描述符分别做什么？为什么多个客户可以共用服务器端口 8000？',
    autoGrade: true,
    points: [
      {
        id: 'listen',
        label: '监听描述符继续等待后续连接',
        keywordGroups: [['监听', 'listen', 'listenfd'], ['继续', '仍然', '留着', '等待']],
      },
      {
        id: 'conn',
        label: '连接描述符服务当前客户',
        keywordGroups: [['连接', 'connfd', '新的描述符', '新描述符'], ['客户', '读写', 'read', 'write', '回音']],
      },
      {
        id: 'tuple',
        label: '用四元组区分共用端口的连接',
        keywordGroups: [['四元组', '源IP', '源端口'], ['区分', '辨别']],
      },
    ],
    reference:
      'accept 返回新的连接描述符，服务器在这个描述符上和当前客户读写回音。监听描述符继续等待下一个客户。多个连接可以共用监听时的端口号，系统用源 IP、源端口、目的 IP、目的端口这四元组区分连接。即使提前关闭监听描述符，已经建立的连接也不受影响。',
    explanation:
      '第 23 页说明服务器维护 1 个监听套接字和多个连接套接字。第 33 页说明多个连接共用监听端口，并用四元组区分。',
    source: { ...source, pages: '第 23、33 页' },
    examTag: '重点',
  },
]
