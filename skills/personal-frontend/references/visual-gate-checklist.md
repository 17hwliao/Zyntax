# 个人界面交付清单

在仓库根目录用 Python 3 执行静态初筛。外部项目将 `--target` 改为源码目录，若目录内已定义 tokens，可省略 `--tokens`。

```sh
python -B skills/personal-frontend/scripts/check_visual_gate.py --target skills/personal-frontend/assets/starter --tokens skills/personal-frontend/assets/tokens.css
python -B skills/personal-frontend/scripts/check_visual_gate.py --target skills/personal-frontend/assets/starter-pop-zine --tokens skills/personal-frontend/assets/tokens-pop-zine.css
```

`--json` 输出五项检查的数组，每项有 `check_id`、`status` 和 `detail`。全部为 `pass` 或 `na` 时退出 0，有缺项或读取错误时退出 1。只在确为单一顶层视图时加 `--single-view`，记录理由，只有切屏可记为 `na`。

| 检查 | 静态证据 | 还须实测 |
| --- | --- | --- |
| semantic-tokens | 定义 `--pf-ground/surface/primary/text/focus/border` 六个同前缀变量并有 `:focus-visible` 规则 | 深浅背景对比、键盘焦点清晰无遮挡 |
| five-buttons | primary、secondary、ghost、danger、icon 五类及 hover、active、focus-visible、disabled 或 aria-disabled | [每种按钮](components.md)逐一检查默认、交互、禁用与适用的加载态 |
| pixel-transition | 网格遮罩、inert、prefers-reduced-motion、中断或超时清理 | [覆盖 → 交换 → 揭示](transitions.md)，连点、超时、失败与减少动态效果下焦点和滚动恢复 |
| button-sound | 本地轻触声或 AudioContext、静音、悬停节流、可见性守卫 | [CARD_HOVER](button-sound.md) 悬停间隔 90ms，键盘、触摸不重复，静音、禁用、隐藏、卸载后不响 |
| surface-hygiene | 拦截 innerHTML/outerHTML 赋值、dangerouslySetInnerHTML、v-html，逐个检查静态 _blank 链接的 noopener 和 noreferrer | 检查实际 URL、输入转义、CSP 和运行时生成的 DOM |

扫描 UTF-8 样式、HTML、JS/TS、JSX/TSX 和常见单文件组件，跳过链接、依赖与常见构建目录。按源码文本匹配，跨文件同名标识可能误报通过，动态拼接或别名可能漏检。即使是常量 HTML 赋值也会被保守标记。请核对命中位置，静态结果不能证明事件已绑定、分支可达、运行时安全或视觉完成。

静态检查只核对变量与交互约定，不限制色值。为当前产品定义变量或映射已有语义值，避免为通过检查导入整套 Neon 样式。

## 实际渲染验收

- 从首屏找到核心内容并执行主操作。检查去掉品牌色和装饰后，布局、排版和操作位置是否仍然服务当前用途。局部修复检查无关界面是否保持原貌。

- 在桌面及 430、390、360、320px 测量视口、滚动区、内容盒和首末项矩形。覆盖长标题、长按钮、至少四项的导航、横竖屏、软键盘和安全区。触控区约 44×44px 起，无裁切、重叠或横向溢出。
- 切换页面和滚动位置，检查背景覆盖、浮层、助手、底栏、状态条及 Toast 避让。记录入口、操作、视口、期望与实测矩形及截图。
- 静态机检不能替代 320–430px 真机几何测量。分别记录桌面与移动结果，注明未覆盖的设备和状态。

## 双样板验收

默认漫画样板和可选 Neon 样板分别通过五项初筛。另在桌面和 430、390、360、320px 实测漫画样板。

- 对比气泡外框与 SVG viewBox，检查长文本、换色、切页和图片解码后的 24px 尖尾、40px 尾侧留白与四边文字间隙。重复刷新同一尺寸不写路径，卸载后无遗留 SVG。
- 用键盘核对外层焦点环、至少 44px 触控区、窄屏放平、减少动态效果、快速切屏和静音。检查 CSP 控制台。
- 选择和拖入图片，打开预览再按 Escape。分别测试待发、已发图片删除、8 秒内撤销、到期、确认清空与离页，核对 ObjectURL 所有权。
