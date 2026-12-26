---
name: fe-core
description: "面向客户品牌、团队后台或已有设计系统的真实前端开发：注入 frontend-core 状态、异步、安全与验收契约，显式禁止套用个人视觉模板。"
argument-hint: "<模块、接口或工程改造需求>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-core — 企业 / 客户 / 已有设计系统 · 纯工程核心

当前任务通过 `/fe-core` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/project-profile.md`
- `~/.codex/skills/frontend-core/references/state-and-data.md`
- `~/.codex/skills/frontend-core/references/async-lifecycle.md`
- `~/.codex/skills/frontend-core/references/runtime-boundaries.md`

## 视觉策略

- 显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。

## 场景交付门禁

1. 严格沿用项目既有设计系统、tokens 与组件库，禁止套用 personal-frontend 黑红 Neon、像素切屏或默认按钮音效。
2. 确保每个事实只有一个权威来源，加载/空/零值/刷新失败/首次失败/结果不明都有独立界面责任。
3. 服务端校验、幂等与权限边界不得由前端隐藏或按钮禁用替代。

## 用户任务输入

$ARGUMENTS
