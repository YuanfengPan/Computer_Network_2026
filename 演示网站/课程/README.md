# 计算机网络 2026 课程站点

这是《计算机网络-2026年秋》的整站骨架。讲解界面使用中文，组件库为 Ant Design。课程原件未改动。

当前只有布局、路由、共享播放器外壳、判题器和各页占位。讲次动画与练习题尚未接入。占位页会写明页面尚未完成，不会假装动画已经存在。

共享播放器用 `useTimelinePlayer` 记录当前时刻。暂停会停表并取消后续帧，画面必须按这个冻结时刻来画，不能在暂停后继续插值。单步前进一小段时间后仍保持暂停，因此可以停在飞行中途。重置回到 0 时刻。窄屏下画布保持可读宽度并允许横滑，播放、暂停、单步、重置按钮保持可点。后续讲次只把自己的过程画进这个外壳，不要另做一套会在暂停后继续动的时钟。

已发布的第三讲可靠传输演示仍在 `演示网站/可靠传输/`，本站点不改那个目录。

## 运行

需要 Node.js 20 或更高版本。

```bash
cd 演示网站/课程
npm install
npm run dev
```

浏览器打开终端里给出的本地地址，默认是 `http://localhost:5174`。

```bash
npm test
npm run build
npm run preview
```

## 目录

- `src/app/`：站点入口、首页、路由表
- `src/shared/`：布局、播放器外壳、判题器
- `src/lectures/l01/` … `l21/`：各讲页面。后续切片替换本目录中的占位
- `src/labs/`、`src/review/`、`src/practice/`：实验、复习、练习占位

后续切片只改自己的目录，不改路由表和 `package.json`。

## GitHub Pages

生产构建的 `base` 是 `/Computer_Network_2026/`，与项目站点地址 `https://yuanfengpan.github.io/Computer_Network_2026/` 一致。`npm run dev` 仍从 `/` 提供服务。`npm run preview` 按同一 Pages 路径提供已构建文件，预览时打开 `http://localhost:4173/Computer_Network_2026/`。

仓库根目录的 GitHub Actions 工作流会安装依赖、跑测试、构建本目录，并把 `dist` 发布到 GitHub Pages。发布前需要仓库管理员在 Settings → Pages 里把 Source 设为 GitHub Actions。GitHub Pages 不会把未知路径回退到 `index.html`，工作流会把构建后的 `index.html` 复制为 `404.html`，这样手机直接打开 `/lectures/01` 这类地址也能进入课程站点。
