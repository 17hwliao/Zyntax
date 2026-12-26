---
name: personal-frontend
description: "为个人网站与 Web 应用提供统一的抽象漫画分镜造型（非方正斜切切角、网点与斜切色块背景、平行四边形控件与破框贴纸，拒绝死板圆角条条框框），同时严格按业务场景决策明暗、布局与配色（不锁死明黄，不默认黑红 Neon）。保留多视图像素网格切屏、五类按钮与默认按钮轻触声。不用于客户品牌、已有设计系统或纯工程任务。"
metadata:
  version: "2.2.0"
license: "Apache-2.0"
---

# 个人前端视觉 · 抽象漫画分镜造型 + 按场景配色

先尊重用户指定风格和既有设计；局部修复不换肤。新建或实质改版个人前端界面时，**将「造型语言」与「业务色彩」拆层**：

- **造型语言默认统一（拒绝标准方正条条框框）**：全部个人新界面默认套用**抽象漫画折角 / 指向分镜（Folded Directional Manga Zine）**造型骨架——聊天框、卡片、提示泡与输入条改用**带明确指向尖尾（折线尖尾指向发话人/目标）与折来折去的不规则折面轮廓**（SVG `non-scaling-stroke` 矢量折边或 `clip-path` 外墨线壳）、斜切折线色块与漫画网点背景、斜切箭头主按钮与微倾折叠标签；**不使用呆板圆角方框、毛玻璃、大面积模糊投影或荧光辉光**。
- **明暗与配色按业务场景决策**：绝不把单一色盘锁死到所有业务。未指定配色时按用途选择色系（阅读用低饱和暖纸、工具/后台用中性灰白与功能蓝青、画布用中性灰或炭灰、创意展示/ACG 才用明黄撞色或作品取色）。仅在明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格，其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。

同一产品内保持组件和交互一致。真实应用的状态、异步、表单、权限、安全、性能和测试，按 `frontend-core` 处理。项目已有设计系统、客户品牌或明确视觉规范时，不套用本模板。

## 先确认适用

- 用户个人项目，或用户明确要求黑红 Neon、Bento、像素转场时使用。
- 客户品牌、企业后台、公共产品已有设计系统时，沿用现有 tokens 和组件；只在用户明确要求时引入本视觉语言。
- 纯工程 Review、回调修复、测试设计、后端或性能问题，不因本 Skill 自动更换视觉。
- 有界修改保留现有布局、字体、依赖和配色，只动所涉区域。

## 交付模式

- 视觉原型：使用明示的演示数据，交付可查看界面；按钮反馈必须标明未保存、未支付或未连接服务。
- 静态成品：完成真实链接、导航、表单入口和资源加载；没有服务能力的动作不伪装为可用。
- 真实应用：视觉层沿用本 Skill，工程约束读取 `../frontend-core/SKILL.md`；通用状态、异步、权限和测试规则以 core 为准，本节只保留视觉层最容易引入的附加检查，不另立一套规则。
- 有界修改：只修所涉区域，不因触发视觉模板而整页换肤。

## 设计与实现

1. 用一句话确定谁在什么场景打开页面、最先要知道什么、接着要做什么。先定信息层级和主要操作，再选 Bento、列表、表格或阅读布局。
2. 新建或改版前读 [视觉语言](references/visual-style.md)、[组件契约](references/components.md) 和 [布局 archetype](references/layouts.md)。优先复用项目已有 tokens、组件和变体。未指定风格的新项目默认套用视觉语言中的「轻波普漫画志造型骨架」，并从「常见场景默认配色映射」按业务场景选择明暗与色彩，可参考 [tokens-pop-zine.css](assets/tokens-pop-zine.css)。
3. 默认参考[折角对话与图片库](assets/starter-pop-zine/index.html)。用 [folded-frame.js](assets/starter/folded-frame.js) 按实测像素绘制气泡、面板和折带。先读[组件安全盒](references/components.md)，移除节点时解绑。新项目先按业务确定内容层级与配色语义，再落轻波普漫画志的描边、分层与按压反馈。检查去掉品牌色和装饰后，用户能否从首屏内容和操作位置认出用途。若仍是通用仪表盘，先调整结构。
4. 仅在明确要求黑红 Neon 或延续既有 Neon 项目时，参考 [tokens.css](assets/tokens.css) 和 [starter](assets/starter/index.html)。其他项目以 [tokens-pop-zine.css](assets/tokens-pop-zine.css) 的造型结构为起点，跳过 Neon 示例配色、细网格和辉光。单独指定深色、Bento 或像素切屏时，只采用指定部分。
5. 涉及路由、视图切换或动效时，必须读 [路由与切屏契约](references/transitions.md)；涉及声音、弹层、表单和真实写入时，读 [按钮音效](references/button-sound.md) 与 `frontend-core` 的运行边界、表单和安全参考。视觉动效不能改变业务状态，声音不能成为唯一反馈。
6. 视觉检查只证明视觉层：实际渲染、桌面/窄屏、长文本、焦点和减少动态效果。接口、权限、保存、安全和并发按 `frontend-core` 验证。

## 强制视觉交付门禁

本门禁适用于新建个人 Web 应用、网站或对视觉层进行实质改版。用户明确要求“不要切屏／不要声音”，或客户品牌、既有设计系统优先时，按明确要求执行并记录例外；不能因为实现麻烦或时间紧而静默降级。

先按[视觉门禁清单](references/visual-gate-checklist.md)运行[静态检查脚本](scripts/check_visual_gate.py)，传入 `--target` 源码目录和可选的 `--tokens` 文件。单视图可加 `--single-view`，自动化可加 `--json`。五项静态结果不能替代实际交互、安全验证与 320–430px 几何测量。

### 路由与切屏

- 有两个及以上路由或顶层视图时，必须实现像素网格遮罩切屏：覆盖 → 交换 → 揭示，按 [路由与切屏契约](references/transitions.md) 执行。
- 优先复用 [route-transition.css](assets/starter/route-transition.css) 与 [route-transition.js](assets/starter/route-transition.js)，按框架路由适配。
- 普通淡入、上移、页面缩放或内容入场动画不能代替顶层切屏。
- 只有单视图页面可以标记 `N/A`；交付时说明原因，并仍实现局部状态反馈。

### 五类按钮

- 个人模板必须暴露 `primary`、`secondary`、`ghost`、`danger`、`icon` 五种语义变体，按 [组件契约](references/components.md) 使用。
- 这不是五套装饰皮肤，也不是要求每个页面同时摆出五个按钮。页面按操作语义选择，但设计系统不能缺少变体。
- 每个变体必须有默认、悬停、按下、聚焦、禁用和适用时的加载状态。

### 固定音效

- 普通按钮和按钮式链接（原生 `button`、`.pf-button`、`.pf-icon-button`、`role="button"`）默认接入 `CARD_HOVER` 轻触声。
- 支持鼠标进入、点击、键盘激活和触摸激活；同一次操作只响一次，悬停 90ms 节流。
- 静音、禁用、隐藏、页面不可见和组件卸载后不播放；声音不能成为成功、失败、保存或权限状态的唯一反馈。

上述任一项缺失时，不得宣称视觉层完成。先修实现或 Skill，不让用户通过反复回滚项目来试错。

## 消费级产品表面门禁

给最终用户使用的界面只展示用户能理解、能操作、并且真的会持续显示的内容。

- 生产界面不暴露原始 design token、sandbox、内部参数、英文 demo 文案或设计系统预览。外观、主题和按钮样式可以作为产品设置出现，但必须使用用户语言、真实生效，并说明保存后的用途。
- 卡片、个人名片、编号和资料编辑器必须承载真实数据或进入核心任务。保存后没有任何展示位置或后续操作的模块直接删除，不以“状态已保存”或“组件可复用”为保留理由。
- 全页图片和视频背景要覆盖目标任务容器。除 `object-fit:cover` 外，还要检查真实渲染矩形、滚动条占位、层级、遮罩、加载失败、桌面和窄屏；局部卡片背景不能冒充页面背景。
- 助手、播放条、导航、状态条、Toast、搜索和聊天面板按实际矩形验证。人物站在播放条上时，脚底对齐播放条上沿；播放条隐藏后回退到导航上沿。状态条与提示必须避让人物或面板，不能与人物、按钮和长文案相交。
- 切页、播放状态变化、窗口缩放、移动导航、横竖屏和软键盘出现后重新计算固定对象关系。`overflow:hidden`、`z-index`、坐标参数或“仍在视口内”不能证明位置和遮挡正确。
- PC 与移动需求分别用真实 Electron／浏览器渲染检查。移动至少覆盖 430、390、360、320px；长标题、长按钮、四个及以上选项、固定底栏和状态反馈必须量测无裁切、无越界、无重叠。
- 移动端固定主导航和悬浮操作条不得依赖内容宽或默认 `flex: 1` 偶然分配合格。逐项量测外层、内容盒、首末项与可命中矩形，确认 320–430px 内无横向溢出、无文字裁切、触控区不小于约 44×44px，且不被安全区、助手、播放条、状态条或 Toast 遮挡。
- 固定或悬浮的操作条、状态条不能永久压住可滚动内容。优先把页面级操作条放进正常布局并让相邻区域为它让位；必须悬浮时，只能用明确的连续排除带或布局占位避免任意滚动位置相交，不能用仅作用于末尾的 `padding-bottom`伪装解决。
- 复合输入框只使用外层容器作为单一焦点指示，内部输入不得再出现第二圈边框或轮廓。图标、光标和占位文字按逻辑起点连续排列，量测最小可用宽度、长占位文字、软键盘和焦点状态。
- 源码正则、`onClick` 已绑定、构建成功、类型检查或单张完成态截图都不能替代视觉与几何证据。交付结论要记录视口、入口、预期几何、实际矩形和截图。

## 安全化要求

通用安全边界以 `frontend-core/references/security-and-permissions.md` 为准；以下是视觉模板交付时最容易遗漏的附加检查：

- 不用 `innerHTML`、`dangerouslySetInnerHTML`、`v-html` 或等价方式渲染不可信内容；动态文本使用文本节点或框架默认转义。
- 不在 localStorage/sessionStorage 保存会话令牌、密码、PII 或其他敏感数据；个人偏好只保存非敏感 UI 状态。
- 外部链接使用明确协议和 `rel="noopener noreferrer"`；不把用户输入直接放进 `href`、`src` 或重定向。
- 第三方脚本、iframe 和 postMessage 按 `frontend-core/references/security-and-permissions.md` 校验来源、目标和 schema。
- 演示表单不宣称已保存；真实表单的 CSRF、权限、幂等和服务端校验由 `frontend-core` 约束。
- 静态演示使用外部 CSS/JS 和保守 CSP；生产以 HTTP 安全头为准，不能只依赖 `meta`。

交付前至少检查：没有真实密钥、会话令牌、PII 或内部地址进入演示资源；没有来源不明的第三方脚本；没有把不可信内容插入 HTML；外部链接协议和 `rel` 正确；涉及登录、权限或敏感数据时已完成 `frontend-core` 的安全参考核对。

## 固定音效

2026-11-29 用户明确指定：个人网页和 Web 应用的普通按钮、按钮式链接在点击、键盘激活、触摸激活及鼠标悬停时统一采用博客的 `CARD_HOVER` 轻触声。使用 [blog-button-tick.wav](assets/blog-button-tick.wav) 或按 [音效来源与参数](references/button-sound.md) 等效合成。

该声音是个人视觉模板的默认，不随主题或按钮变体更换。项目明确声音要求优先；客户、企业、公共产品需要先确认是否启用。

一次操作保留一声语义反馈；页面切换音与普通按钮音避免叠加。沿用静音/音量开关，悬停独立节流；触屏兼容事件不重复发声，禁用控件和卸载后不播放。声音只是附加反馈，不能成为成功、失败或保存状态的唯一依据。

## 资产

- [默认漫画样板](assets/starter-pop-zine/index.html)提供展示、阅读、工具、创作四个场景，演示本地对话与附件的撤销清理。
- [折角控制器](assets/starter/folded-frame.js)独立于配色。挂载后调用 `PersonalFrontendFold.mount(root)`，同尺寸切换形态时用 `refresh(root)`，单节点移除前用 `unmount(element)`，页面结束时用 `destroy()`。

默认个人项目优先参考 [tokens-pop-zine.css](assets/tokens-pop-zine.css) 的造型变量，并按业务场景挑选或自定义配色，不得机械照搬单一色盘。非 Neon 项目不得直接照抄 `assets/tokens.css` 色值，也不得直接套用 `.pf-grid-bg` 或 `--pf-glow`。像素切屏跟随项目自身底色与描边接缝。

- [tokens-pop-zine.css](assets/tokens-pop-zine.css)：默认轻波普漫画志造型变量（描边、硬偏移阴影、圆角与间距）及按业务场景拆分的配色示例（工具、阅读、展示、创作工作区）。
- [tokens.css](assets/tokens.css)：仅显式点名黑红 Neon 时使用的可选示例 tokens。
- [starter/index.html](assets/starter/index.html)：交互与组件结构参考（内含可选 Neon 配色，非 Neon 项目只复用结构与交互机制）。
- [route-transition.css](assets/starter/route-transition.css) 与 [route-transition.js](assets/starter/route-transition.js)：可复用的像素网格切屏控制器。
- [blog-button-tick.wav](assets/blog-button-tick.wav)：按钮轻触声。

## 协作与维护

本 Skill 与 `frontend-core` 是两个独立职责：视觉包负责“看起来是什么样”，工程核心负责“状态、回调、安全、性能和测试是否可信”。

只在后续实际使用暴露视觉问题或用户提出新偏好时调整；不把单次例外改成全局禁令。来源、保留项和未采用项见 [来源与取舍](references/sources.md)。

仓库提供本地 `UserPromptSubmit` 注入器 [frontend_runtime_hook.py](scripts/frontend_runtime_hook.py)，用于在个人前端任务中提醒加载本 Skill 并执行强制门禁。Hook 仍受宿主信任机制约束，不能替代实际实现和验证。

## 许可

Copyright (C) 2026 17hwliao。Apache-2.0。许可见 [LICENSE](LICENSE)。
