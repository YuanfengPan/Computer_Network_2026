# 第三讲动画演示：可靠传输

这是《计算机网络-2026年秋》第三讲“传输层（2）：可靠传输”的交互演示站点。讲解依据同仓库课件 `课程资料/01-课件/第三讲_传输层(2)可靠传输.pptx`，课程原文件未被改动。

## 运行

需要 Node.js 20 或更高版本。

```bash
cd 演示网站/可靠传输
npm install
npm run dev
```

浏览器打开终端里给出的本地地址，默认是 `http://localhost:5173`。

生产构建：

```bash
npm run build
npm run preview
```

`npm run build` 的资源路径按 GitHub Pages 项目站点设置为 `/Computer_Network_2026/`。本地预览请打开 `http://localhost:4173/Computer_Network_2026/`。开发服务器仍使用站点根路径。

## 演示内容

- 不可靠信道：比特差错、丢包、乱序
- rdt 1.0 乌托邦协议
- 停等 rdt 2.0，以及带序号的 rdt 2.1 / 2.2
- rdt 3.0 超时重传，可注入丢包、确认丢失、确认延迟和分组出错
- 停等利用率与流水线窗口
- 回退 N、选择重传
- TCP 字节序号、捎带确认和快速重传

协议动画使用 SVG。导航、卡片、选项卡、对话框和控件使用 shadcn/ui。
