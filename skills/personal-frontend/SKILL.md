---
name: personal-frontend
description: "在用户个人项目或明确要求黑红 Neon 视觉模板时，生成或重构网页与 Web 应用界面，提供视觉 tokens、布局、组件、动效与音效；不用于客户品牌、已有设计系统或纯工程任务。通用状态、异步、安全与测试约束由 frontend-core 负责。"
metadata:
  version: "2.0.0"
license: "GPL-3.0-only"
---

# 个人前端视觉模板 · 黑红 Neon

本 Skill 只负责个人视觉层：黑底红色 Neon、Bento 主次、像素轮廓、细网格、局部辉光和像素网格转场。它不拥有通用前端工程规则。

真实应用的状态、异步、表单、权限、安全、性能和测试，按 `frontend-core` 处理。项目已有设计系统、客户品牌或明确视觉规范时，不套用本模板。

## 先确认适用

- 用户个人项目，或用户明确要求黑红 Neon、Bento、像素转场时使用。
- 客户品牌、企业后台、公共产品已有设计系统时，沿用现有 tokens 和组件；只在用户明确要求时引入本视觉语言。
- 纯工程 Review、回调修复、测试设计、后端或性能问题，不因本 Skill 自动更换视觉。
- 有界修改保留现有布局、字体、依赖和配色，只动所涉区域。

## 交付模式

- 视觉原型：使用明示的演示数据，交付可查看界面；按钮反馈必须标明未保存、未支付或未连接服务。
- 静态成品：完成真实链接、导航、表单入口和资源加载；没有服务能力的动作不伪装为可用。
- 真实应用：视觉层沿用本 Skill，工程约束读取 `../frontend-core/SKILL.md`；本 Skill 不重复状态、异步、权限和测试规则。
- 有界修改：只修所涉区域，不因触发视觉模板而整页换肤。

## 设计与实现

1. 用一句话确定谁在什么场景打开页面、最先要知道什么、接着要做什么。先定信息层级和主要操作，再选 Bento、列表、表格或阅读布局。
2. 新建或改版前读 [视觉语言](references/visual-style.md)、[组件契约](references/components.md) 和 [布局 archetype](references/layouts.md)。优先复用项目已有 tokens、组件和变体。
3. 视觉基线使用 [tokens.css](assets/tokens.css)。主题通过同一套语义 tokens 贯穿页面、控件和浮层；布局由布局 archetype 承担，不把页面结构写进颜色 token。
4. 使用 [starter](assets/starter/index.html) 作为当前黑红 Neon 的结构和组件参考；按项目技术栈改编，不直接复制整页，也不把 demo 数据当作真实契约。
5. 涉及动效、声音、弹层、表单和真实写入时，读 [按钮音效](references/button-sound.md) 与 `frontend-core` 的运行边界、表单和安全参考。视觉动效不能改变业务状态，声音不能成为唯一反馈。
6. 视觉检查只证明视觉层：实际渲染、桌面/窄屏、长文本、焦点和减少动态效果。接口、权限、保存、安全和并发按 `frontend-core` 验证。

## 安全化要求

视觉模板不得引入以下问题：

- 不用 `innerHTML`、`dangerouslySetInnerHTML`、`v-html` 或等价方式渲染不可信内容；动态文本使用文本节点或框架默认转义。
- 不在 localStorage/sessionStorage 保存会话令牌、密码、PII 或其他敏感数据；个人偏好只保存非敏感 UI 状态。
- 外部链接使用明确协议和 `rel="noopener noreferrer"`；不把用户输入直接放进 `href`、`src` 或重定向。
- 第三方脚本、iframe 和 postMessage 按 `frontend-core/references/security-and-permissions.md` 校验来源、目标和 schema。
- 演示表单不宣称已保存；真实表单的 CSRF、权限、幂等和服务端校验由 `frontend-core` 约束。
- 静态演示使用外部 CSS/JS 和保守 CSP；生产以 HTTP 安全头为准，不能只依赖 `meta`。

交付前至少检查：没有真实密钥、会话令牌、PII 或内部地址进入演示资源；没有来源不明的第三方脚本；没有把不可信内容插入 HTML；外部链接协议和 `rel` 正确；涉及登录、权限或敏感数据时已完成 `frontend-core` 的安全参考核对。

## 固定音效

2026-11-29 用户明确指定：个人网页和 Web 应用的普通按钮点击、键盘激活、触摸激活及鼠标悬停统一采用博客的 `CARD_HOVER` 轻触声。使用 [blog-button-tick.wav](assets/blog-button-tick.wav) 或按 [音效来源与参数](references/button-sound.md) 等效合成。

该声音是个人视觉模板的默认，不随主题或按钮变体更换。项目明确声音要求优先；客户、企业、公共产品需要先确认是否启用。

一次操作保留一声语义反馈；页面切换音与普通按钮音避免叠加。沿用静音/音量开关，悬停独立节流；触屏兼容事件不重复发声，禁用控件和卸载后不播放。声音只是附加反馈，不能成为成功、失败或保存状态的唯一依据。

## 资产

- [tokens.css](assets/tokens.css)：当前黑红 Neon 的语义颜色、字体、间距、圆角、焦点和减少动态效果基线。
- [starter/index.html](assets/starter/index.html)：当前 Neon 的 shell、布局、组件、状态和交互参考。
- [blog-button-tick.wav](assets/blog-button-tick.wav)：按钮轻触声。

## 协作与维护

本 Skill 与 `frontend-core` 是两个独立职责：视觉包负责“看起来是什么样”，工程核心负责“状态、回调、安全、性能和测试是否可信”。

只在后续实际使用暴露视觉问题或用户提出新偏好时调整；不把单次例外改成全局禁令。来源、保留项和未采用项见 [来源与取舍](references/sources.md)。

## 许可

GPL-3.0-only。许可见 [LICENSE](LICENSE)。
