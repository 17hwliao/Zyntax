# Zyntax 工作流设计与多场景视觉指南

Zyntax 将前端开发拆成两层可独立演进、又能协同工作的 Skill：

- **`frontend-core`**（工程大脑）：守住状态归属、异步竞态与取消、表单、安全、权限、可访问性、28 条分级专项规则与验收证据，**不绑定视觉风格**。
- **`personal-frontend`**（视觉与交互引擎）：采用**造型语言与业务色彩解耦**的设计——默认使用「折角指向抽象漫画分镜」造型骨架（告别方正圆角条条框框），但明暗、饱和度与配色严格按业务场景决策（不锁死明黄，黑红 Neon 仅显式点名可选）。

## 一、四层工作流架构

```mermaid
flowchart LR
  U["用户输入需求 / 斜杠命令"] --> R["1. 触发与路由层<br/>UserPromptSubmit Hook / 7 类 /fe-* 命令"]
  R -->|"企业 / 客户 / 纯工程<br/>/fe-core /fe-perf /fe-async /fe-arch /fe-dom"| C["2A. frontend-core<br/>工程不变量 + 28 条分层规则<br/>(显式禁用个人视觉换肤)"]
  R -->|"个人新应用 / 界面改版<br/>/fe-app /fe-ui / 个人目录自动激活"| B["2B. 双 Skill 协同<br/>frontend-core 管状态与安全<br/>personal-frontend 管造型与交互"]
  B --> A["3. 零依赖运行时资产<br/>tokens-pop-zine.css (4 场景色盘)<br/>folded-frame.js (像素安全盒折角)<br/>route-transition.js (像素切屏)<br/>blog-button-tick.wav (轻触声)"]
  C --> G["4. 自动化验收闭环<br/>check_visual_gate.py (双样板 5 项门禁)<br/>run_evals.py (9 个离线评测)<br/>validate.ps1 + 71 项单测 + 320-430px 实测"]
  A --> G
```

### 触发与隔离机制

| 任务类型 | 触发方式 | 加载能力 | 视觉策略 |
| :--- | :--- | :--- | :--- |
| 个人新应用 / 完整功能 | `/fe-app`（或个人目录 Hook 自动激活） | `frontend-core` + `personal-frontend` | 折角漫画造型 + 按场景选色 + 交互门禁 |
| 个人视觉改版与界面打磨 | `/fe-ui` | `personal-frontend` + Web 界面 6 条 + 几何批处理规则 | 局部修复不换肤，改版按场景选色 |
| 客户品牌 / 企业后台 / 已有设计系统 | `/fe-core` | 仅 `frontend-core` | **显式禁用**个人视觉，沿用原有方正设计系统 |
| 性能 / 架构 / 异步 / 原生 DOM 专项 | `/fe-perf` `/fe-arch` `/fe-async` `/fe-dom` | `frontend-core` 对应专项规则 | **显式禁用**换肤，精准注入最小上下文 |
| 显式点名黑红 Neon | 提示词明确指定「黑红 Neon」或延续旧 Neon 项目 | `personal-frontend` + `assets/tokens.css` | 仅点名启用，其他情况禁止默认黑红 |

## 二、造型与色彩解耦：四大业务场景示例

同一套**折角指向漫画骨架**（不规则折面轮廓、清晰墨线、尖尾指向、无毛玻璃、无荧光辉光），随业务用途自动切换明暗、色相与折角强度：

### 1. 创意展示与 AI 聊天工具（`data-pf-scene="showcase"`）

![创意展示与 AI 聊天场景](../assets/previews/scene-01-showcase-chat.jpg)

- **配色**：明黄画布（`#f8e15c`）+ 暖米白内容卡（`#fdf4ec`）+ 墨黑描边（`#121110`）+ 朱红主按钮（`#e64533`）+ 冰蓝点缀（`#3ea8cf`）。
- **适用**：AI 对话工具、个人作品集、ACG / 社区 / 活动专题页。

### 2. 长文阅读与个人知识库（`data-pf-scene="reading"`）

![长文阅读与知识库场景](../assets/previews/scene-02-reading-kb.jpg)

- **配色**：低饱和暖砂纸面（`#f1ebe0`）+ 暖白正文页（`#fffdf8`）+ 墨线（`#201d19`）+ 森绿/靛蓝（`#1f5f5b` / `#31569c`）。
- **适用**：技术博客、读书笔记、个人 Wiki；折角集中在目录书签与段落旁注泡，正文区保持零网点干扰。

### 3. 效率工作台与批量核验（`data-pf-scene="workspace"`）

![效率工作台与数据核验场景](../assets/previews/scene-03-workspace-table.jpg)

- **配色**：冷静灰蓝底（`#e8eef6`）+ 纯白表格卡（`#ffffff`）+ 功能蓝主操作（`#2563eb`）；红/黄/绿严格留给错误、警告与通过状态。
- **适用**：个人数据表、批量核对工具与日常效率面板；表格列强制 `tabular-nums` 等宽对齐。

### 4. 暗色创作与媒体工作室（`data-pf-scene="studio"`）

![暗色创作工作室场景](../assets/previews/scene-04-dark-studio.jpg)

- **配色**：低彩度炭灰工作区（`#171a20`）+ 深灰面板（`#232934`）+ 亮灰墨线（`#edf2f8`）+ 天青/薰衣草紫选区（`#38bdf8` / `#c084fc`）。
- **适用**：绘图、音频、视频时间轴与创意工具，确保画布素材色准不被刺眼霓虹污染。

## 三、真实可运行样板（`starter-pop-zine`）

仓库内置零依赖漫画样板 [`skills/personal-frontend/assets/starter-pop-zine/index.html`](../skills/personal-frontend/assets/starter-pop-zine/index.html)，接入像素级折角控制器 [`folded-frame.js`](../skills/personal-frontend/assets/starter/folded-frame.js)、像素切屏 [`route-transition.js`](../skills/personal-frontend/assets/starter/route-transition.js) 与 `CARD_HOVER` 按钮轻触声，完整覆盖桌面与 320–430px 窄屏：

| 桌面端（创意展示 1280px） | 桌面端（暗色创作 1280px） | 移动端（390px 窄屏） |
| :---: | :---: | :---: |
| ![桌面端创意展示渲染](../assets/previews/starter-desktop.png) | ![桌面端暗色创作渲染](../assets/previews/starter-studio.png) | ![390px 窄屏实测渲染](../assets/previews/starter-mobile-390.png) |

## 四、关键工程护栏（避免异形 UI 翻车）

1. **像素级安全盒几何（禁止百分比拉伸 SVG）**：`folded-frame.js` 通过单一全局 `ResizeObserver` + `requestAnimationFrame` 先读后写批处理，按元素真实像素 `(W, H)` 重绘 `viewBox="0 0 W H"`；尖尾恒定 `24px`、折边振幅 `≤ 8px`，配合 `40px`（尖尾侧）/ `18–24px`（其余三边）文字安全内边距，长短文案永不撞线，尺寸未变时零重复写入。
2. **焦点环不被 `clip-path` 裁切**：规则 [`ui-shaped-focus-and-safe-box.md`](../skills/frontend-core/rules/web-interface/ui-shaped-focus-and-safe-box.md) 约束将 `clip-path` 只放在内部装饰伪元素上，可聚焦外层保持完整矩形命中区与 `:focus-visible` 焦点环；窄屏 `≤ 480px` 自动放平旋转倾斜并保证 ≥ 44×44px 触控区。
3. **本地附件资源生命周期闭环**：预览图片支持单删 8 秒撤销与清空确认，撤销过期或页面卸载（`pagehide`）时统一 `URL.revokeObjectURL` 释放内存，杜绝泄漏。
4. **双样板静态门禁 + 离线评测 + 单测**：每次提交经由 `validate.ps1` 自动校验 28 条规则索引、7 个场景命令、9 个离线评测、双样板 5 项视觉门禁及 71 项单元测试。
