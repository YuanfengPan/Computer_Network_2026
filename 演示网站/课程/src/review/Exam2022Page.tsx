import { Alert, Anchor, Collapse, Typography } from 'antd'
import { Link } from 'react-router-dom'
import { BottleneckFigure, DistanceVectorFigure, WirelessAccessFigure } from './figures'
import { LectureButtons, ReviewHeader, ReviewLinks } from './ReviewChrome'
import './review.css'

const { Paragraph, Text } = Typography

function GuideBlock({
  ask,
  look,
  lectures,
  caution,
}: {
  ask: string
  look: string[]
  lectures: string[]
  caution?: string
}) {
  return (
    <div>
      <Paragraph>{ask}</Paragraph>
      <Text strong>导读时先核对</Text>
      <ul>
        {look.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      {caution ? (
        <Alert type="info" showIcon title="本页不补的内容" description={caution} style={{ marginBottom: 12 }} />
      ) : null}
      <LectureButtons ids={lectures} />
    </div>
  )
}

export default function Exam2022Page() {
  return (
    <div className="review-page course-page">
      <ReviewHeader title="2022 考题导读" source="课程资料/04-往年题/2022考题.pdf" />
      <Paragraph>
        试卷共 4 页、8 道大题，标题为北京大学信息科学技术学院考试试卷。PDF 只有题目，没有官方答案。下面按原文整理题干，插图按试卷重绘。推导若出现，只说明课件里能对上的机制，不把它写成阅卷标准答案。
      </Paragraph>
      <Alert
        type="warning"
        showIcon
        title="原题绝对不考"
        description="第 21 讲写明知识点可能重复考，但原题绝对不考。这套题用来检查机制有没有串起来，不要背原句。"
        style={{ marginBottom: 16 }}
      />
      <div className="review-anchor">
        <Anchor
          affix={false}
          items={[
            { key: 'q1', href: '#q1', title: '一、排头阻塞' },
            { key: 'q2', href: '#q2', title: '二、HTTP 版本' },
            { key: 'q3', href: '#q3', title: '三、TCP 与 GBN/SR' },
            { key: 'q4', href: '#q4', title: '四、距离向量' },
            { key: 'q5', href: '#q5', title: '五、校验位下界' },
            { key: 'q6', href: '#q6', title: '六、无线主机入网' },
            { key: 'q7', href: '#q7', title: '七、拥塞窗口' },
            { key: 'q8', href: '#q8', title: '八、存储无限大' },
          ]}
        />
      </div>
      <Collapse
        defaultActiveKey={['q1', 'q4', 'q6', 'q7']}
        items={[
          {
            key: 'q1',
            label: <span id="q1">一、排头阻塞（10 分）</span>,
            children: (
              <GuideBlock
                ask="什么是排头阻塞 “Head-of-line Blocking”。在网络层与传输层中，哪个（些）场景中会出现 HOL 阻塞？请简要描述这些场景。"
                look={[
                  '第 12 讲把排头阻塞写成：队列前面的报文要等，后面的报文即使对应输出端口空闲也要等。',
                  '第 11 讲把 TCP 多流复用中的同类等待称为队头阻塞：一个流丢包后，后面已到达的数据也要等。',
                  '答题时分别写清网络层和传输层的场景，不要只给名词翻译。',
                ]}
                lectures={['12', '11']}
              />
            ),
          },
          {
            key: 'q2',
            label: <span id="q2">二、HTTP 版本（10 分）</span>,
            children: (
              <GuideBlock
                ask="某同学从一台主机向同一个服务器请求 3 个图片 P1、P2、P3。使用 HTTP 1.0、HTTP 1.1、HTTP 1.1-pipeline、HTTP 2、HTTP 3 这 5 种版本，HTTP 请求与响应的过程有什么不同？"
                look={[
                  'HTTP/1.0 缺省非持久连接：每个对象一次建立、传输、关闭。',
                  'HTTP/1.1 缺省持久连接；pipeline 可以连续发请求，但要按序响应。',
                  'HTTP/2 允许请求和响应交错。HTTP/3 把 TCP 换成 UDP 加 QUIC。',
                  '题目要的是 3 个图片的请求与响应过程差异，按版本对照写，不要展开大纲不要求的实现细节。',
                ]}
                lectures={['03', '11']}
              />
            ),
          },
          {
            key: 'q3',
            label: <span id="q3">三、TCP 可靠传输（15 分）</span>,
            children: (
              <GuideBlock
                ask="TCP 的可靠传输方案被认为是结合了回退 N（GBN）与选择重传（SR）两种方法。（1）请写出 TCP 中至少 2 个来自 GBN 的特性与至少 2 个来自 SR 的特性。每个特性显式说明是来自 GBN 还是 SR，并说明它的优点。（9 分）（2）请写出 TCP 可靠传输中至少 1 个在 GBN、SR 都没出现过的特性，并说明好处。（6 分）"
                look={[
                  '第 08 讲写明：TCP 可看成 GBN 与 SR 的混合体。计时器只对准最早未确认报文段，这与 GBN 类似；超时只重传部分数据，这与 SR 类似。',
                  '同一讲还写了累积确认、缓存失序报文段、超时后只重传包含最小序号的未确认报文段。',
                  'GBN、SR 课堂上没有的特性，可对照该讲后来补充的快速重传、按 RTT 估计超时、选择确认等，并写清好处。',
                  '每个特性都要标明来自 GBN 还是 SR，或标明两者都没有。',
                ]}
                lectures={['08']}
              />
            ),
          },
          {
            key: 'q4',
            label: <span id="q4">四、距离向量与毒性逆转（15 分）</span>,
            children: (
              <div>
                <Paragraph>
                  给定下图网络拓扑，采用距离向量进行路由。初始时，每个节点只知道到达相邻节点的距离。采用毒性逆转预防无穷计数问题。假设每轮交换距离向量，每个节点的信息都能“瞬间”到达邻居结点。
                </Paragraph>
                <DistanceVectorFigure />
                <Paragraph>
                  （1）写出第一轮交换后，节点 E 到各个结点的距离与下一跳。（3 分）
                </Paragraph>
                <Paragraph>
                  （2）写出收敛之后，节点 E 到各个结点的距离与下一跳。（3 分）
                </Paragraph>
                <Paragraph>
                  （3）假设 F 与 E 之间链路发生故障，A 与 E 之间要发送多少条消息才能重新收敛，写出详细过程。（4 分）
                </Paragraph>
                <Paragraph>
                  （4）如果不用毒性逆转，那么 F 与 E 之间发生链路故障后，节点 A 与 E 之间发送消息的过程是怎样的？（5 分）
                </Paragraph>
                <GuideBlock
                  ask="先在图上标出初始时 E 只知道到 A、D、F 的距离，再按距离向量规则逐轮更新。"
                  look={[
                    '图中代价为：A–B 为 2，B–C 为 7，A–E 为 5，E–F 为 4，E–D 为 6，C–D 为 2。',
                    '第（1）（2）问要同时写距离和下一跳，不要只写一个最短路数字。',
                    '第（3）（4）问要写 A 与 E 之间的消息过程。有无毒性逆转时，过程不同。',
                    '第 14 讲说明：毒性逆转是若到某目的的下一跳是某邻居，则告诉该邻居距离为无穷；它不能解决一般的无穷计数。',
                  ]}
                  lectures={['14']}
                  caution="试卷没有给出第（3）（4）问的官方消息序列，讲义也没有这张拓扑的逐步表。本页不填写消息条数，也不把收敛结果延伸成未经逐轮核对的过程。"
                />
              </div>
            ),
          },
          {
            key: 'q5',
            label: <span id="q5">五、单比特纠错校验位（10 分）</span>,
            children: (
              <GuideBlock
                ask="某种编码方案，每次传输 m=11 个比特并附带 r 位校验位。现需要在发生单比特错误时，能够检测并纠正。请问 r 的下界是多少，并给出证明。"
                look={[
                  '第 17 讲给出纠正单比特错误的下界：(m+r+1) ≤ 2^r。',
                  '把 m=11 代入后，要检查相邻两个 r 哪一个开始满足，并写出证明，不要只给一个数字。',
                  '大纲把纠正单比特错误所需校验位下界列为差错控制重点。',
                ]}
                lectures={['17']}
              />
            ),
          },
          {
            key: 'q6',
            label: <span id="q6">六、无线主机发送数据（15 分）</span>,
            children: (
              <div>
                <Paragraph>
                  考虑以下网络，图中部分接口的 IP 地址与 MAC 地址已经给出。一台新进入网络的无线主机想要给目的主机发送数据。假设网关路由器已经拥有了这个网络正常工作所需要的所有信息。
                </Paragraph>
                <WirelessAccessFigure />
                <Paragraph>
                  （1）在往目的主机真正发送用户数据前，无线主机需要做哪些准备工作？每个工作的目的是什么，需要传输哪些消息？请尽可能写出发送用户数据前所有的准备步骤以及所涉及的消息。如果消息是广播，请显式指出。（8 分）
                </Paragraph>
                <Paragraph>
                  （2）假设以太网交换机最初没有存储任何信息。请写出在准备工作完成后，以太网交换机上所存储的内容。（3 分）
                </Paragraph>
                <Paragraph>
                  （3）假设无线主机分配得到 IP 地址 192.168.1.6/29，其 MAC 地址为 00:00:00:00:00:06。请写出它往目的主机发送的用户数据，在所经过的每一跳链路上，所封装的链路层地址与网络层地址。其中，如果你认为某个地址不需填写或者没有意义，可以填 NA。（4 分）
                </Paragraph>
                <GuideBlock
                  ask="第（1）问与第 21 讲的综合例子同类：先关联，再取得地址，再取得下一跳链路层地址。第（3）问要按跳写地址，IP 地址是否保持、MAC 是否逐跳改变，要分开看。"
                  look={[
                    '图中已给出的地址包括：WiFi AP 无线侧 192.168.1.5/29、00:00:00:00:00:05，有线侧 192.168.1.4/29、00:00:00:00:00:04；交换机旁 192.168.1.3/29、00:00:00:00:00:03 与 192.168.1.2/29、00:00:00:00:00:02；DHCP 服务器 192.168.1.7/29、00:00:00:00:00:07；网关 192.168.1.1/29、00:00:00:00:00:01 与 192.168.1.9/29、00:00:00:00:00:09；目的主机 192.168.1.10/29、00:00:00:00:00:10。',
                    '无线主机自己的地址只出现在第（3）问题干里。',
                    '第 18、19 讲说明：跨子网时 IP 保持两端，链路层地址逐跳改变；802.11 帧在基础设施方式下使用多个地址字段。',
                    '交换机会逆向学习源 MAC。第（2）问要写准备工作完成后表里有什么，不要凭空增加图上没有的主机。',
                  ]}
                  lectures={['19', '18', '13', '20', '21']}
                  caution="交换机端口编号没有画在图上。本页不编造端口号，也不把准备过程中每一帧的到达顺序写成官方记录。"
                />
              </div>
            ),
          },
          {
            key: 'q7',
            label: <span id="q7">七、丢包、DCTCP 与 BBR（15 分）</span>,
            children: (
              <div>
                <Paragraph>
                  下图中给出了一个网络拓扑，带宽 B2 远小于 B1 与 B3。主机 A 不断网主机 B 发送数据，且数据产生速率远大于 B1、B2、B3。试卷原文写作「不断网」。
                </Paragraph>
                <BottleneckFigure />
                <Paragraph>
                  （1）哪些拥塞控制算法是基于丢包来减少拥塞窗口？请写出至少 4 个，只需写出算法名字，不需要说明算法流程。（4 分）
                </Paragraph>
                <Paragraph>
                  （2）除了丢包事件，拥塞控制算法还可能根据其他指标来降低拥塞窗口。请至少写出 2 种这样的指标，每种指标写出至少 1 个对应的拥塞控制算法。（4 分）
                </Paragraph>
                <Paragraph>
                  （3）若图中主机 A 采用基于丢包的拥塞控制，请根据图中变量写出收敛后期望的拥塞窗口大小（单位：bit）。（3 分）
                </Paragraph>
                <Paragraph>
                  （4）若主机 A 使用的是 DCTCP，在两个交换机上标记 ECN 的阈值都是 K&lt;min&#123;Q1, Q2&#125;，则收敛后的期望拥塞窗口大小是多少？若使用的是 BBR，收敛后的期望拥塞窗口大小又是多少？单位均为 bit。（3 分）
                </Paragraph>
                <Paragraph>
                  （5）有说法认为，BBR 在广域网中更有性能优势，该说法是否成立，为什么？（1 分）
                </Paragraph>
                <GuideBlock
                  ask="先认清瓶颈是 B2，再用第 09、10 讲区分：哪些算法等丢包才减窗，哪些看时延、带宽或 ECN。"
                  look={[
                    '第 09 讲的 Tahoe、Reno 以丢包事件调节窗口。第 10 讲还写了 BIC、CUBIC 等与丢包相关的算法，以及 Vegas 看 RTT、Westwood 看带宽估计、DCTCP 看 ECN、BBR 看瓶颈带宽与往返传播时延。',
                    '大纲要求 BIC 与 CUBIC 的基本思想、BBR 的优化目标、DCTCP 三方任务。BBR 算法过程不要求，DCTCP 发送端计算公式不要求。',
                    '第 10 讲写明：传统 TCP 的目标接近 BDP 加上瓶颈缓冲；BBR 的目标是 BDP。图中队列为 Q1、Q2，时延为 D1、D2、D3。',
                    '第（5）问要结合课件里 BBR 与传统 TCP 的目标差异来判断，不要另引试卷没有给出的测量数据。',
                  ]}
                  lectures={['09', '10']}
                  caution="图中带宽、延迟和队列都是符号，没有具体数值。本页不代入未给出的数字，也不写出试卷未给出的窗口公式结果。"
                />
              </div>
            ),
          },
          {
            key: 'q8',
            label: <span id="q8">八、存储无限大（10 分）</span>,
            children: (
              <GuideBlock
                ask="假如网络中所有设备的存储空间都可以无限大，那么对移动性管理、网络路由、可靠传输分别可以带来哪些好处？"
                look={[
                  '这是一道综合辨析题。分别回到移动性、路由和可靠传输，看哪些机制是因为缓存、表项或窗口受存储限制才需要。',
                  '移动性见第 19 讲，路由见第 14 讲，可靠传输见第 08 讲。',
                  '三部分都要写，不要只讨论其中一层。',
                ]}
                lectures={['19', '14', '08']}
                caution="试卷没有给出这道题的官方答案。本页只指出应对回哪些讲次，不代写一份标准答案。"
              />
            ),
          },
        ]}
      />
      <div style={{ marginTop: 16 }}>
        <ReviewLinks
          links={[
            { to: '/review', label: '返回复习总览' },
            { to: '/review/syllabus', label: '期末大纲' },
            { to: '/review/exam-skills', label: '答题写法' },
            { to: '/lectures/21', label: '第 21 讲' },
          ]}
        />
      </div>
      <Paragraph type="secondary">
        返回 <Link to="/review">复习总览</Link>。
      </Paragraph>
    </div>
  )
}
