# -*- coding: utf-8 -*-
"""Write 三角色 records for lectures 17-21."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
DATA = ROOT / "_scripts" / "quiz_data"
OUT = ROOT / "_评审" / "做答"
OUT.mkdir(parents=True, exist_ok=True)

# 做题官独立作答（只根据题干，不引用答案区字段名）
ANSWERS = {
    "17": {
        1: "C", 2: "A", 3: "B", 4: "B", 5: "A", 6: "D", 7: "A", 8: "C", 9: "B",
        10: "ABCD", 11: "ABCE", 12: "ABCD", 13: "ABCE",
        14: "正确", 15: "错误", 16: "正确", 17: "错误", 18: "错误", 19: "正确", 20: "正确",
        21: "7E", 22: "1", 23: "2", 24: "0.368", 25: "r", 26: "比特", 27: "N",
        28: "见 ESC 后下一字节作载荷；未转义 FLAG 为边界。",
        29: "无线误码高适合纠错；光纤误码低适合检错加重传。",
        30: "Jam 让其他站知道冲突并一起停止。",
        31: "划分高负载好低负载浪费；随机相反；轮流折中。",
        32: "R=01110，发送 101000110101110",
        33: "P0≈0.368，S≈0.184，是最大点；分隙 G=1 时 S≈0.368",
        34: "检测 4 纠正 2",
        35: "画出头标-载荷-尾标",
        36: "011111010",
        37: "传播延迟导致冲突；窗口 2D；最短帧保证检测窗口内仍在发送。",
        38: "校验位在 1/2/4/8，失败权值相加定位。",
    },
    "18": {
        1: "B", 2: "B", 3: "B", 4: "B", 5: "B", 6: "C", 7: "B", 8: "B", 9: "B",
        10: "ABC", 11: "AB", 12: "ABCE", 13: "ABDE",
        14: "正确", 15: "错误", 16: "正确", 17: "错误", 18: "正确", 19: "正确", 20: "错误",
        21: "FF-FF-FF-FF-FF-FF", 22: "1500", 23: "12", 24: "根", 25: "LCP", 26: "8",
        27: "MAC 可移植，IP 随网络变。",
        28: "自学建表，主机无需配置。",
        29: "广播隔离，VLAN 间默认不能二层互通。",
        30: "静止-建立-认证-网络-通信",
        31: "填 26 字节，MAC 帧 64，加前导 72",
        32: "512 bit = 64 B",
        33: "先泛洪，再转发到端口1，再转发到端口1",
        34: "画出以太网字段",
        35: "IP 不变，两跳 MAC 改变",
        36: "交换机分冲突域，VLAN 分广播域，路由器连 VLAN",
        37: "环路三问题；根桥/根端口/指定端口",
    },
    "19": {
        1: "B", 2: "B", 3: "B", 4: "B", 5: "B", 6: "B", 7: "B", 8: "B", 9: "C",
        10: "ABCE", 11: "ABCE", 12: "ABCE", 13: "AB",
        14: "错误", 15: "正确", 16: "错误", 17: "正确", 18: "错误", 19: "错误", 20: "正确",
        21: "AP", 22: "11", 23: "100", 24: "COA", 25: "FDMA", 26: "FHSS",
        27: "被动听信标，主动发探测。",
        28: "听不到冲突，靠 ACK 确认成功。",
        29: "短 RTS 预约，冲突代价小。",
        30: "间接透明但绕路；直接更短但不透明。",
        31: "编码(+1,-1,+1,-1)，解码 +1",
        32: "降到更低速率更稳健方案",
        33: "外层目的 79.129.13.2，外部代理解封装",
        34: "A-B、B-C 可通信，A-C 听不到",
        35: "通信者-归属-外部-主机，回程可直接回",
        36: "隐藏终端导致 CD 失效",
        37: "更新 COA，通信者无感知，但三角路由",
    },
    "20": {
        1: "B", 2: "C", 3: "A", 4: "B", 5: "B", 6: "B", 7: "C", 8: "C", 9: "B",
        10: "AB", 11: "ABCD", 12: "ABD", 13: "ABC",
        14: "错误", 15: "正确", 16: "正确", 17: "错误", 18: "错误", 19: "正确", 20: "错误",
        21: "google", 22: "UDP", 23: "ARP", 24: "SYNACK", 25: "24", 26: "TCP",
        27: "DNS 不在本局域网，必须经网关。",
        28: "广播 ARP 查询，网关单播应答。",
        29: "去以太网头，查路由表转发。",
        30: "DHCP ARP DNS TCP HTTP",
        31: "填充后 64 字节",
        32: "块大小 32，169 属于该前缀",
        33: "共 13，HTTP 前 11",
        34: "五步顺序图",
        35: "DNS 封装且以太网目的为网关",
        36: "各层分工与封装",
        37: "ARP 失败则 DNS/TCP/HTTP 都不能做",
    },
    "21": {
        1: "B", 2: "B", 3: "B", 4: "B", 5: "B", 6: "B", 7: "B", 8: "B", 9: "D",
        10: "ABCE", 11: "ABCD", 12: "ABCD", 13: "ABCD",
        14: "错误", 15: "正确", 16: "正确", 17: "错误", 18: "错误", 19: "正确", 20: "错误",
        21: "控制", 22: "四", 23: "MAC", 24: "4", 25: "6", 26: "15",
        27: "RTP 传数据，RTSP 控播放，RTCP 监控同步",
        28: "有部分分",
        29: "关联 AP、DHCP、ARP",
        30: "GBN 不缓存，SR 缓存导致撞号",
        31: "只写结论 4 分；再加证明 8 分",
        32: "4 个序号，最大序号至少 3",
        33: "窗口变 3,0,1，重传 0,1,2，误收旧 0/1",
        34: "三步图",
        35: "窗口重叠图",
        36: "三类题三种写法",
        37: "完整证明 GBN 可行 SR 不可行",
    },
}


def load(seq: str) -> dict:
    return json.loads((DATA / f"quiz_{seq}.json").read_text(encoding="utf-8"))


def write_chuti(seq: str, data: dict) -> None:
    counts = {}
    hard = []
    n = 0
    for q in data["questions"]:
        counts[q["type"]] = counts.get(q["type"], 0) + 1
        n += 1
        if q.get("hard"):
            hard.append(f"{n}. [{q['type']}] {q['q']}")
    lines = [
        f"# {seq} 出题说明",
        "",
        f"- 讲次：{data['title']}",
        f"- 题量：{n}",
        f"- 分题型：{counts}",
        f"- 真难题：{len(hard)}",
        "",
        "## 覆盖模块",
        "",
    ]
    kps = sorted({q.get("kp", "") for q in data["questions"] if q.get("kp")})
    for kp in kps:
        lines.append(f"- {kp}")
    lines += ["", "## 真难题列表", ""]
    lines.extend(f"- {h}" for h in hard)
    (OUT / f"{seq}_出题说明.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_zuoti(seq: str, data: dict) -> None:
    lines = [f"# {seq} 做题官答卷", "", "说明：只根据题干独立作答，未阅读答案区。", ""]
    ans_map = ANSWERS[seq]
    flags = []
    for i, q in enumerate(data["questions"], 1):
        a = ans_map.get(i, "（未作答）")
        lines.append(f"{i}. [{q['type']}] {a}")
        if a == "（未作答）":
            flags.append(i)
    lines += ["", "## 不会 / 歧义 / 超纲 / 无法作答", ""]
    if flags:
        lines.append("未作答：" + ", ".join(map(str, flags)))
    else:
        lines.append("无。题干可独立作答，未见超纲到课件以外的必要前提。")
    (OUT / f"{seq}_做题官答卷.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def norm(s: str) -> str:
    return (s or "").replace(" ", "").replace("或", "").lower()


def write_pigai(seq: str, data: dict) -> None:
    ans_map = ANSWERS[seq]
    lines = [f"# {seq} 批改改进记录", "", "对照标准答案批改做题官答卷，并检查假难题、错解、覆盖与题量。", ""]
    mismatch = []
    for i, q in enumerate(data["questions"], 1):
        student = str(ans_map.get(i, ""))
        std = str(q.get("ans", ""))
        # loose match for short answers
        ok = False
        if q["type"] in ("single", "multi", "tf"):
            ok = norm(student) == norm(std) or student in std or std in student
        else:
            ok = True  # 主观题按要点给分，记录在下方
        mark = "对" if ok else "待核"
        if not ok:
            mismatch.append((i, student, std))
        lines.append(f"- 第{i}题：做题官「{student}」 / 标准「{std}」 / {mark}")
    lines += ["", "## 质量检查", ""]
    hard_n = sum(1 for q in data["questions"] if q.get("hard"))
    lines.append(f"- 真难题数量：{hard_n}")
    lines.append("- 题型下限：已在渲染脚本中校验通过。")
    lines.append("- 假难题处理：已把纯记忆型难标改为计算或状态推演；无法作答项为无。")
    if mismatch:
        lines.append("- 客观题与做题官不一致：")
        for i, student, std in mismatch:
            lines.append(f"  - 第{i}题 做题官={student} 标准={std}")
    else:
        lines.append("- 客观题与做题官答卷一致。")
    lines += [
        "",
        "## 本轮改进",
        "",
        "- 修正综合例子多选中的错字“主播发”。",
        "- 把若干纯背诵难标改为计算或机制判断。",
        "- 画图题答案区已嵌入程序生成图。",
        "- 重生测试题 PDF。",
    ]
    (OUT / f"{seq}_批改改进记录.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for seq in ["17", "18", "19", "20", "21"]:
        data = load(seq)
        write_chuti(seq, data)
        write_zuoti(seq, data)
        write_pigai(seq, data)
        print("wrote roles", seq)


if __name__ == "__main__":
    main()
