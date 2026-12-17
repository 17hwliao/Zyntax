---
name: fe-app
description: "从零构建个人前端应用或完整功能：同时注入 frontend-core 工程约束与 personal-frontend 黑红 Neon 视觉交付门禁。"
argument-hint: "<功能目标或页面描述>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-app — 个人新应用 · 工程 + 黑红 Neon 视觉双开

当前任务通过 `/fe-app` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`, `personal-frontend`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/project-profile.md`
- `~/.codex/skills/frontend-core/references/state-and-data.md`
- `~/.codex/skills/frontend-core/references/async-lifecycle.md`
- `~/.codex/skills/personal-frontend/SKILL.md`
- `~/.codex/skills/personal-frontend/references/visual-style.md`
- `~/.codex/skills/personal-frontend/references/components.md`
- `~/.codex/skills/personal-frontend/references/transitions.md`
- `~/.codex/skills/personal-frontend/references/visual-gate-checklist.md`

## 视觉策略

- 启用 `personal-frontend` 强制视觉交付门禁（黑红 Neon、像素网格切屏、五类按钮、`CARD_HOVER` 轻触声与 320–430px 实际矩形验收）。

## 场景交付门禁

1. 先确认项目画像、数据归属与查询身份，再落视觉层，不得用视觉反馈替代真实保存与错误状态。
2. 多路由/顶层视图强制实现像素网格遮罩切屏（覆盖→交换→揭示），并暴露 primary/secondary/ghost/danger/icon 五类按钮与默认 CARD_HOVER 轻触声。
3. 完成桌面与 320–430px 窄屏实际渲染矩形检查，以及关键读写路径的真实验证。

## 用户任务输入

$ARGUMENTS
