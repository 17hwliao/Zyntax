# 框架差异

先识别项目真实框架、版本和渲染模式，再使用对应语义。不要把 React 的模式套到 Vue/Svelte，也不要把某个版本的 API 当成所有版本都有。

## 识别

从 `package.json`、锁文件、构建配置、路由目录和服务端入口确认：

- 框架与主版本。
- CSR/SSR/SSG/RSC/岛屿/混合渲染。
- 路由与数据加载方式。
- 状态/请求/表单/样式方案。
- 构建器和部署目标。

## React

首包问题查[条件加载](../rules/react-performance/bundle-conditional-lazy-load.md)，组件接口复杂时查[显式变体](../rules/component-composition/comp-avoid-boolean-props.md)和[复合组件](../rules/component-composition/comp-compound-components.md)。

- 组件渲染、Effect、事件和异步回调的职责分开；Error Boundary 捕获渲染子树错误，不捕获普通事件和异步回调。
- Effect 的 setup/cleanup 对称；StrictMode 双执行不能造成重复订阅或写入。
- 依赖数组表达闭包契约；不要用禁用 lint 掩盖不稳定引用。
- 需要稳定事件回调时按当前版本能力使用；不要假设新 API 在旧版本存在。
- SSR/RSC 区分服务端和客户端边界；浏览器 API 只在客户端执行。
- React Compiler/自动 memo 不改变状态归属和异步身份设计。

## Next.js

服务端等待查[并行与流式边界](../rules/nextjs-performance/next-server-parallel-streaming.md)，跨端载荷查[最小视图字段](../rules/nextjs-performance/next-minimize-rsc-serialization.md)。

- 区分 Server/Client Component、Server Action、Route Handler 和客户端请求。
- 不在客户端组件中泄露服务端密钥；环境变量按公开前缀规则使用。
- 注意 hydration 不一致、缓存语义、动态/静态渲染和请求去重。
- Server Action 仍需服务端授权、校验和幂等，不因为“在服务端”就自动安全。
- 路由缓存、预取和数据失效按当前版本文档核对。

## Vue

- 响应式引用、`watch`/`watchEffect` 的停止和异步回调身份明确。
- 组件卸载后不继续写 store 或 DOM。
- `v-html` 等同原始 HTML 注入，必须有可信清洗。
- SSR 注意服务端单例状态污染和客户端 hydration。

## Nuxt

- 区分 `useFetch`/`useAsyncData` 等服务端/客户端数据语义、缓存和 key。
- 不在服务端共享用户状态；请求上下文和租户隔离明确。
- 客户端插件、第三方脚本和 hydration 边界受控。

## Svelte/SvelteKit

- 响应式语句、store 订阅和异步回调的清理明确。
- 服务端 `load` 与客户端导航的数据/错误契约一致。
- 组件销毁后不继续写 store 或 DOM。

## Astro

- 岛屿组件的 hydration 指令按交互需要选择；静态内容不强行水合。
- 客户端脚本最小化；第三方嵌入和表单按安全边界处理。
- 多框架岛屿之间不共享隐式全局状态。

## 原生/轻量栈

控制台按需查[批量读写](../rules/native-dom/dom-batch-updates-no-thrashing.md)、[事件委托](../rules/native-dom/dom-delegation-and-cleanup.md)与[表格焦点](../rules/native-dom/dom-safe-text-and-table-perf.md)。

- 使用语义 HTML 和原生表单能力；手写 DOM 更新时集中管理创建/销毁。
- 事件委托注意目标匹配和清理；不要用 `innerHTML` 渲染不可信内容。
- 路由、状态和请求能力不足时再引入小库，不默认上大型框架。

## 桌面与移动宿主

Electron 窗口或 Capacitor WebView 先确认宿主事件语义，再查[启动与恢复](../rules/desktop-mobile-runtime/host-lifecycle-init-race.md)、[桥接背压](../rules/desktop-mobile-runtime/host-ipc-batch-and-backpressure.md)及[宿主变体](../rules/component-composition/comp-decouple-host-variants.md)。

## 通用规则

- 框架 API 以项目当前版本文档为准；不确定时查版本对应文档。
- 不擅自换框架、路由、状态库或构建器。
- 框架的“自动优化”不能替代身份、取消、权限和失败状态设计。
