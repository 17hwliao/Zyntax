---
name: fe-arch
description: "消除布尔 Props 爆炸、拆分臃肿宿主组件并厘清状态归属：注入状态归属规范与全部 4 条组件组合架构专项规则。"
argument-hint: "<需要拆分或重构的组件路径/描述>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-arch — 组件组合与状态架构重构

当前任务通过 `/fe-arch` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/state-and-data.md`
- `~/.codex/skills/frontend-core/rules/component-composition/comp-avoid-boolean-props.md`
- `~/.codex/skills/frontend-core/rules/component-composition/comp-compound-components.md`
- `~/.codex/skills/frontend-core/rules/component-composition/comp-lift-state-explicit-slots.md`
- `~/.codex/skills/frontend-core/rules/component-composition/comp-decouple-host-variants.md`

## 视觉策略

- 显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。

## 场景交付门禁

1. 禁止继续叠加互斥布尔开关（如 mobile/editing/compact 混排），改用显式变体、复合组件或具名插槽。
2. 将平台/宿主适配留在外壳层，保持核心业务逻辑跨端可复用且状态归属单一。
3. 不因架构重构顺手更改视觉风格，确保既有交互语义与类型检查通过。

## 用户任务输入

$ARGUMENTS
