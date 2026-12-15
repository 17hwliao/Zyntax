---
name: frontend-core
description: "实现、修改或审查前端应用时，用于确定项目画像、状态与数据架构、异步回调安全、表单、权限安全、可访问性、性能与测试验收。不绑定视觉风格；纯后端、纯视觉审美或已有明确工程规范时按需使用，不覆盖项目既有契约。"
metadata:
  version: "1.1.0"
license: "Apache-2.0"
---

# 前端工程核心

本 Skill 管前端工程判断，不管品牌视觉。它负责把页面从“能看”推进到“状态正确、回调安全、失败可恢复、权限可信、性能与测试有证据”。

视觉模板由 `personal-frontend` 负责。项目已有设计系统、品牌规范或客户视觉时，只使用本 Skill 的工程部分，不套用个人视觉包。

## 先做项目画像

开始新项目、新功能、跨页改动或不确定现有契约时，先读 [项目画像](references/project-profile.md)。从仓库、现有页面、接口和配置推断；能从代码确认的不要询问，只有会改变架构、权限、数据或验收范围的信息才需要用户确认。

画像至少明确：

- 产品类型、主要用户与首要任务。
- 技术栈、框架版本、渲染方式与构建方式。
- 数据来源、服务端状态、URL 状态、表单状态和局部状态的归属。
- 登录、角色、租户、敏感数据与不可信输入。
- 国际化、可访问性、性能预算和测试范围。
- 这是视觉原型、静态成品、真实应用还是有界修改。

## 工程不变量

- 同一个事实只有一个权威来源。服务端数据、URL、表单和局部 UI 状态不要互相复制成多份可写副本。
- 缓存与请求以查询身份为键：账号、租户、资源、筛选、排序、页码都属于身份。
- 每个异步回调都要有归属、身份校验、取消或忽略策略和清理路径。成功、错误、`finally` 都不能让旧操作改写新状态。
- 加载中、成功但为空、真实零值、刷新中、刷新失败、首次失败和结果不明必须区分。不能用空数组、默认数值或成功提示掩盖失败。
- HTTP 成功、业务成功、服务端确认保存是不同层次。反馈以该操作真实契约为准。
- 客户端校验改善体验，服务端校验决定真实结果；前端门闩不能替代服务端幂等、权限和事务。
- 权限控制必须在服务端生效。隐藏按钮、路由守卫和前端角色判断只改善体验，不是授权边界。
- 表单失败保留输入；自动保存区分草稿版本与最后确认保存版本。
- 语义 HTML、键盘路径、可见焦点、可读名称和错误关联是默认要求，不是视觉完成后的附加项。
- 性能优化基于测量；没有运行证据时不凭肉眼宣称流畅，也不为简单页面预装复杂优化。
- 验证只证明它实际覆盖的层面。构建成功、模拟数据、单次顺序返回和截图不能推出生产可靠。

## 按任务读取

原则与边界按下表查阅 `references/`。需要具体实现或改造代码时，先读[专项规则索引](rules/INDEX.md)，按技术栈、问题症状、优先级和标签只打开命中的 1–3 条规则。保留原有异步和业务写入约束，性能收益以测量为准。

| 任务 | 读取 |
| --- | --- |
| 新项目、新功能、架构取舍、跨页改动 | [项目画像](references/project-profile.md)、[状态与数据](references/state-and-data.md)、[框架差异](references/frameworks.md) |
| 请求、筛选、搜索、分页、回调、竞态、取消 | [异步与生命周期](references/async-lifecycle.md)、[运行边界](references/runtime-boundaries.md) |
| 表单、草稿、自动保存、多步流程 | [表单与校验](references/forms-and-validation.md)、[可访问性与输入](references/accessibility-and-input.md) |
| 写入、重复提交、支付、删除、结果不明 | [运行边界](references/runtime-boundaries.md)、[安全与权限](references/security-and-permissions.md) |
| API 对接、错误映射、分页、幂等、并发冲突 | [API 契约](references/api-contract.md)、[状态与数据](references/state-and-data.md) |
| 登录、角色、租户、XSS、CSRF、iframe、第三方脚本 | [安全与权限](references/security-and-permissions.md) |
| 大数据列表、首屏、包体、动效性能 | [性能](references/performance.md) |
| 测试设计、失败注入、验收、交付表述 | [测试与验证](references/testing-and-verification.md)、[验证与收尾](references/verification.md) |
| 框架版本相关 API、SSR、RSC、hydration、响应式系统 | [框架差异](references/frameworks.md) |
| 国际化、locale/时区、RTL、格式化、SEO | [国际化与 SEO](references/localization-and-seo.md) |
| 并行读取、首包拆分、高频重绘 | [React 性能](rules/INDEX.md#react-性能) · `react-performance/` |
| 服务端瀑布、序列化与请求去重 | [Next.js 与 RSC 性能](rules/INDEX.md#nextjs-与-rsc-性能) · `nextjs-performance/` |
| 互斥属性、组合、状态归属与宿主变体 | [组件组合架构](rules/INDEX.md#组件组合架构) · `component-composition/` |
| 长列表、重复遍历与静态计算 | [渲染与长列表性能](rules/INDEX.md#渲染与长列表性能) · `rendering-performance/` |
| 布局偏移、锚点、动效与可分享视图 | [Web 界面工程细节](rules/INDEX.md#web-界面工程细节) · `web-interface/` |
| 冷启动、恢复与高频桥接 | [Electron 与 Capacitor 宿主运行](rules/INDEX.md#electron-与-capacitor-宿主运行) · `desktop-mobile-runtime/` |
| 布局读写、事件委托与增量表格 | [原生 JS 与 DOM 控制台](rules/INDEX.md#原生-js-与-dom-控制台) · `native-dom/` |

## 实现顺序

1. 先确认项目画像、现有契约和本次交付模式。已有设计系统时沿用其 tokens、组件和视觉规则。
2. 先做一条纵向读取路径：真实查询身份、加载、成功、空、零值、失败和恢复入口都能被看见。
3. 再做一条纵向写入路径：同步提交门闩、服务端确认、超时或结果不明后的核实、输入保留和不自动重放。
4. 补齐横切边界：键盘与焦点、权限、不可信内容、CSP/CSRF/会话与敏感数据、性能预算和必要的观测信息。
5. 按风险选择验证：类型检查、构建、单元/组件、契约、E2E、故障注入、可访问性和视觉检查。只报告真实运行过的证据。

## 与视觉 Skill 的边界

需要个人黑红 Neon 模板时，视觉、组件、布局和音效读取 `personal-frontend`。真实应用任务仍以本 Skill 的状态、异步、安全、可访问性、性能和测试约束为准。

视觉包不能覆盖以下内容：假装保存成功、隐藏真实错误、用颜色替代语义、用前端隐藏替代权限、因为动画或音效改变业务状态。

用户明确要求代码 Review、审计或修复复核时，沿用项目既定 Review 流程；本 Skill 只提供前端检查面和工程判断，不另起一套 Review 流程。

## 完成标准

- 本次涉及的读取、空、零、失败、刷新和结果不明状态都有界面责任与恢复动作。
- 所有并发请求、定时器、订阅、事件监听和异步回调都有身份、取消/忽略与清理策略。
- 写入操作有重复提交防护；结果不明时不会自动重放，已知契约下才使用幂等核实。
- 表单错误可定位，失败保留输入；服务端校验和权限没有被前端逻辑替代。
- 键盘、焦点、名称、对比度和减少动态效果没有因视觉实现被破坏。
- 不可信内容、URL、第三方脚本、iframe 和消息来源有明确安全边界；会话与 PII 没有进入 URL、日志或不必要存储。
- 明确列出实际运行的检查、证据边界和仍未验证的条件。

## 许可

Copyright (C) 2026 17hwliao。Apache-2.0。许可见 [LICENSE](LICENSE)。
