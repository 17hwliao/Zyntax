<!-- 由 scripts/build_rule_index.py --write 自动生成，请勿手工编辑。 -->
# 前端专项规则索引

先按症状和技术栈筛选，再按影响顺序打开相关的 1–3 条。用真实测量检验预期收益。

## 总览统计

共 28 条规则，覆盖 7 个类别。

| 优先级 | 规则数 |
| --- | ---: |
| CRITICAL | 5 |
| HIGH | 11 |
| MEDIUM-HIGH | 1 |
| MEDIUM | 8 |
| LOW-MEDIUM | 2 |
| LOW | 1 |

## 按优先级速查（CRITICAL → LOW）

| 优先级 | 规则 | 类别 | 标签 | 预期收益 |
| --- | --- | --- | --- | --- |
| CRITICAL | [并行读取独立资源，按查询身份提交结果](react-performance/async-parallel-independent.md) | React 性能 | waterfall、abort-signal、race | 让两个独立请求的等待时间接近较慢的一项，避免旧结果覆盖新视图 |
| CRITICAL | [只在打开面板时加载重模块并丢弃过期结果](react-performance/bundle-conditional-lazy-load.md) | React 性能 | dynamic-import、bundle、cleanup | 将低频编辑器移出初始下载和解析路径，关闭后不再回写 |
| CRITICAL | [让独立服务端区块并行读取并分段输出](nextjs-performance/next-server-parallel-streaming.md) | Next.js 与 RSC 性能 | rsc、suspense、ttfb | 让页面外壳和较快区块先到达，缩短慢查询造成的首字节等待 |
| CRITICAL | [用显式变体排除互斥的布尔组合](component-composition/comp-avoid-boolean-props.md) | 组件组合架构 | variants、props、types | 在类型检查时拦截只读模式仍能提交等矛盾配置 |
| CRITICAL | [用代次和清理函数隔离冷启动与恢复初始化](desktop-mobile-runtime/host-lifecycle-init-race.md) | Electron 与 Capacitor 宿主运行 | resume、generation、cleanup | 阻止较慢的冷启动覆盖恢复后的新状态，回收迟到的监听句柄 |
| HIGH | [在获得同意且首屏就绪后再启动分析脚本](react-performance/bundle-defer-third-party.md) | React 性能 | analytics、consent、third-party | 减少非关键脚本争抢主线程，分析服务中断时主流程仍可用 |
| HIGH | [跨服务端与客户端边界只传视图字段](nextjs-performance/next-minimize-rsc-serialization.md) | Next.js 与 RSC 性能 | rsc、dto、serialization | 缩小 RSC 载荷，避免无关字段进入浏览器 |
| HIGH | [用复合组件限定同一面板的共享状态](component-composition/comp-compound-components.md) | 组件组合架构 | compound-components、context、slots | 允许局部调整工具栏和内容，隔离同时挂载的多个面板 |
| HIGH | [共享尺寸观察器并分批读写动态几何](rendering-performance/render-batch-geometry-observer.md) | 渲染与长列表性能 | resize-observer、layout、animation-frame | 避免列表逐项同步布局和卸载后残留的绘制任务 |
| HIGH | [测量长列表后再选择跳过绘制或虚拟化](rendering-performance/render-virtualize-content-visibility.md) | 渲染与长列表性能 | virtualization、content-visibility、focus | 减少屏外布局与绘制，同时保留原有键盘路径 |
| HIGH | [让锚点避开固定栏并隔离抽屉滚动](web-interface/ui-scroll-margin-and-overscroll.md) | Web 界面工程细节 | anchor、overscroll、focus | 保持跳转目标可见，减少滚动到边缘时背景误动 |
| HIGH | [为异形控件保留外层焦点环与文字安全盒](web-interface/ui-shaped-focus-and-safe-box.md) | Web 界面工程细节 | focus-visible、clip-path、safe-box | 防止尖尾侵入正文和裁剪键盘焦点 |
| HIGH | [为动态数字、图片和异步区块预留空间](web-interface/ui-tabular-nums-layout-stability.md) | Web 界面工程细节 | cls、tabular-nums、aspect-ratio | 减少数据刷新与资源解码时相邻内容的位移 |
| HIGH | [为高频桥接事件设置批量上限与背压](desktop-mobile-runtime/host-ipc-batch-and-backpressure.md) | Electron 与 Capacitor 宿主运行 | ipc、bridge、backpressure | 限制在途桥调用和积压量，降低突发采样对界面线程的占用 |
| HIGH | [分离布局读写并批量挂载新节点](native-dom/dom-batch-updates-no-thrashing.md) | 原生 JS 与 DOM 控制台 | layout、fragment、reflow | 减少批量更新过程中的强制同步布局 |
| HIGH | [把动态行事件和可取消刷新绑定到同一容器生命周期](native-dom/dom-delegation-and-cleanup.md) | 原生 JS 与 DOM 控制台 | delegation、abort-controller、refresh | 避免重复监听与过期请求在切页后更新控制台 |
| MEDIUM-HIGH | [在同一次服务端渲染中按查询身份去重](nextjs-performance/next-request-dedup-and-caching.md) | Next.js 与 RSC 性能 | cache、identity、dedup | 合并同一权限范围的重复读取，同时隔离租户和用户 |
| MEDIUM | [在渲染期从当前输入推导显示值](react-performance/rerender-derived-no-effect.md) | React 性能 | derived-state、effect、filter | 消除同步派生状态造成的额外提交和旧值闪现 |
| MEDIUM | [把播放进度订阅放到实际显示进度的叶节点](react-performance/rerender-isolate-high-freq.md) | React 性能 | profiler、subscription、audio | 让高频更新只触发局部提交，减少列表重复渲染 |
| MEDIUM | [分开订阅频繁变化的状态和稳定派发函数](react-performance/rerender-split-hooks-context.md) | React 性能 | context、reducer、hooks | 让只派发操作的控件避开无关的 Context 广播 |
| MEDIUM | [把平台能力适配留在宿主外壳](component-composition/comp-decouple-host-variants.md) | 组件组合架构 | adapter、host、capabilities | 同一套业务判断可在桌面、移动与嵌入环境复用 |
| MEDIUM | [按共享范围放置状态并用插槽传递界面](component-composition/comp-lift-state-explicit-slots.md) | 组件组合架构 | children、slots、state | 缩短参数传递链，避免局部输入牵动无关区域 |
| MEDIUM | [限定过渡属性并允许连续反向操作](web-interface/ui-no-transition-all-interruptible.md) | Web 界面工程细节 | transition、interruption、reduced-motion | 减少布局抖动，避免动画中断导致交互卡住 |
| MEDIUM | [从 URL 恢复可分享的视图状态](web-interface/ui-url-synced-view-state.md) | Web 界面工程细节 | url、history、pagination | 让刷新、链接分享和前进后退得到一致的分页与筛选结果 |
| MEDIUM | [按行增量更新纯文本并保留键盘焦点](native-dom/dom-safe-text-and-table-perf.md) | 原生 JS 与 DOM 控制台 | table、textcontent、focus | 避免不可信内容被解析为标签，刷新时保持焦点和输入 |
| LOW-MEDIUM | [为重复关联建索引并只排序一次](rendering-performance/render-avoid-repeated-iteration.md) | 渲染与长列表性能 | map、set、sorting | 将每行全表查找改成一次建表后按键读取 |
| LOW-MEDIUM | [为持续装饰动画提供暂停和休眠路径](web-interface/ui-pausable-ambient-motion.md) | Web 界面工程细节 | motion、visibility、pause | 减少后台持续绘制，保留用户明确的暂停选择 |
| LOW | [外提静态配置，隔离昂贵的同步计算](rendering-performance/render-hoist-static-work.md) | 渲染与长列表性能 | intl、regex、allocation | 减少热路径中重复创建的格式化器和固定匹配规则 |

## 按类别浏览

### React 性能

- `CRITICAL` [并行读取独立资源，按查询身份提交结果](react-performance/async-parallel-independent.md)
- `CRITICAL` [只在打开面板时加载重模块并丢弃过期结果](react-performance/bundle-conditional-lazy-load.md)
- `HIGH` [在获得同意且首屏就绪后再启动分析脚本](react-performance/bundle-defer-third-party.md)
- `MEDIUM` [在渲染期从当前输入推导显示值](react-performance/rerender-derived-no-effect.md)
- `MEDIUM` [把播放进度订阅放到实际显示进度的叶节点](react-performance/rerender-isolate-high-freq.md)
- `MEDIUM` [分开订阅频繁变化的状态和稳定派发函数](react-performance/rerender-split-hooks-context.md)

### Next.js 与 RSC 性能

- `CRITICAL` [让独立服务端区块并行读取并分段输出](nextjs-performance/next-server-parallel-streaming.md)
- `HIGH` [跨服务端与客户端边界只传视图字段](nextjs-performance/next-minimize-rsc-serialization.md)
- `MEDIUM-HIGH` [在同一次服务端渲染中按查询身份去重](nextjs-performance/next-request-dedup-and-caching.md)

### 组件组合架构

- `CRITICAL` [用显式变体排除互斥的布尔组合](component-composition/comp-avoid-boolean-props.md)
- `HIGH` [用复合组件限定同一面板的共享状态](component-composition/comp-compound-components.md)
- `MEDIUM` [把平台能力适配留在宿主外壳](component-composition/comp-decouple-host-variants.md)
- `MEDIUM` [按共享范围放置状态并用插槽传递界面](component-composition/comp-lift-state-explicit-slots.md)

### 渲染与长列表性能

- `HIGH` [共享尺寸观察器并分批读写动态几何](rendering-performance/render-batch-geometry-observer.md)
- `HIGH` [测量长列表后再选择跳过绘制或虚拟化](rendering-performance/render-virtualize-content-visibility.md)
- `LOW-MEDIUM` [为重复关联建索引并只排序一次](rendering-performance/render-avoid-repeated-iteration.md)
- `LOW` [外提静态配置，隔离昂贵的同步计算](rendering-performance/render-hoist-static-work.md)

### Web 界面工程细节

- `HIGH` [让锚点避开固定栏并隔离抽屉滚动](web-interface/ui-scroll-margin-and-overscroll.md)
- `HIGH` [为异形控件保留外层焦点环与文字安全盒](web-interface/ui-shaped-focus-and-safe-box.md)
- `HIGH` [为动态数字、图片和异步区块预留空间](web-interface/ui-tabular-nums-layout-stability.md)
- `MEDIUM` [限定过渡属性并允许连续反向操作](web-interface/ui-no-transition-all-interruptible.md)
- `MEDIUM` [从 URL 恢复可分享的视图状态](web-interface/ui-url-synced-view-state.md)
- `LOW-MEDIUM` [为持续装饰动画提供暂停和休眠路径](web-interface/ui-pausable-ambient-motion.md)

### Electron 与 Capacitor 宿主运行

- `CRITICAL` [用代次和清理函数隔离冷启动与恢复初始化](desktop-mobile-runtime/host-lifecycle-init-race.md)
- `HIGH` [为高频桥接事件设置批量上限与背压](desktop-mobile-runtime/host-ipc-batch-and-backpressure.md)

### 原生 JS 与 DOM 控制台

- `HIGH` [分离布局读写并批量挂载新节点](native-dom/dom-batch-updates-no-thrashing.md)
- `HIGH` [把动态行事件和可取消刷新绑定到同一容器生命周期](native-dom/dom-delegation-and-cleanup.md)
- `MEDIUM` [按行增量更新纯文本并保留键盘焦点](native-dom/dom-safe-text-and-table-perf.md)
