---
name: fe-dom
description: "面向原生 JavaScript + Vite 控制台项目：注入原生栈边界、可访问性及全部 3 条原生 DOM 性能与安全规则。"
argument-hint: "<控制台页面、表格或交互改造目标>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-dom — 原生 JS / DOM 管理控制台专项

当前任务通过 `/fe-dom` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/frameworks.md`
- `~/.codex/skills/frontend-core/references/accessibility-and-input.md`
- `~/.codex/skills/frontend-core/rules/native-dom/dom-batch-updates-no-thrashing.md`
- `~/.codex/skills/frontend-core/rules/native-dom/dom-delegation-and-cleanup.md`
- `~/.codex/skills/frontend-core/rules/native-dom/dom-safe-text-and-table-perf.md`

## 视觉策略

- 显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。

## 场景交付门禁

1. DOM 读写分离防止强制同步回流，批量挂载使用 DocumentFragment。
2. 动态行交互统一使用容器事件委托与 AbortController 生命周期清理，刷新期间目标行被删须明确退出加载态。
3. 不可信数据一律用 textContent / 文本节点渲染禁止 innerHTML，增量更新表格时保持当前键盘焦点与输入选区。

## 用户任务输入

$ARGUMENTS
