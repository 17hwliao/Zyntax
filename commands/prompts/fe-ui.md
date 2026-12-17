---
name: fe-ui
description: "面向个人项目的视觉改版、响应式修复与交互细节打磨：同时注入黑红 Neon 视觉门禁与全部 5 条 Web 界面工程细节规则。"
argument-hint: "<页面、组件或界面交互打磨目标>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-ui — 个人视觉改版与 Web 界面工程细节打磨

当前任务通过 `/fe-ui` 激活 Zyntax 场景注入（涉及 Skill：`personal-frontend`, `frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/personal-frontend/SKILL.md`
- `~/.codex/skills/personal-frontend/references/visual-style.md`
- `~/.codex/skills/personal-frontend/references/components.md`
- `~/.codex/skills/personal-frontend/references/layouts.md`
- `~/.codex/skills/personal-frontend/references/transitions.md`
- `~/.codex/skills/personal-frontend/references/visual-gate-checklist.md`
- `~/.codex/skills/frontend-core/rules/web-interface/ui-tabular-nums-layout-stability.md`
- `~/.codex/skills/frontend-core/rules/web-interface/ui-scroll-margin-and-overscroll.md`
- `~/.codex/skills/frontend-core/rules/web-interface/ui-no-transition-all-interruptible.md`
- `~/.codex/skills/frontend-core/rules/web-interface/ui-url-synced-view-state.md`
- `~/.codex/skills/frontend-core/rules/web-interface/ui-pausable-ambient-motion.md`

## 视觉策略

- 启用 `personal-frontend` 强制视觉交付门禁（黑红 Neon、像素网格切屏、五类按钮、`CARD_HOVER` 轻触声与 320–430px 实际矩形验收）。

## 场景交付门禁

1. 落齐像素网格切屏、五类按钮与 CARD_HOVER 轻触声；不得输出占位 demo 参数或无落点的编辑模块。
2. 强制检查 tabular-nums 防数字跳动、scroll-margin-top、弹层 overscroll-behavior、禁止 transition: all 及 prefers-reduced-motion。
3. 按实际渲染矩形验收桌面与 430/390/360/320px 窄屏，确认无裁切、无遮挡、无越界。

## 用户任务输入

$ARGUMENTS
