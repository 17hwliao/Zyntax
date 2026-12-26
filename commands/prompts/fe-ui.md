---
name: fe-ui
description: "按使用场景改进界面和交互，局部修复保留原有风格，同时应用 6 条 Web 界面规则与动态几何批处理规则。"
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
- `~/.codex/skills/frontend-core/rules/web-interface/ui-shaped-focus-and-safe-box.md`
- `~/.codex/skills/frontend-core/rules/rendering-performance/render-batch-geometry-observer.md`

## 视觉策略

- 先尊重用户指定风格和既有设计，局部修复不换肤。新建个人界面默认采用抽象漫画分镜造型（有指向尖尾与折来折去的不规则折面轮廓、网点折线背景、斜切控件，拒绝呆板方正条条框框，不用毛玻璃与辉光），再按用途选择明暗、布局、排版、密度和配色，不锁死明黄撞色。仅在明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格。其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。启用 `personal-frontend` 强制视觉交付门禁（多视图像素网格遮罩切屏跟随项目底色（覆盖→交换→揭示）、primary/secondary/ghost/danger/icon 五类按钮、默认 `CARD_HOVER` 轻触声、桌面与 320–430px 实际矩形验收）。

## 场景交付门禁

1. 局部修复保留原有风格和布局，改版先找出妨碍核心操作的部分。不得输出占位 demo 参数或无落点的编辑模块。
2. 强制检查 tabular-nums 防数字跳动、scroll-margin-top、弹层 overscroll-behavior、禁止 transition: all 及 prefers-reduced-motion。
3. 按实际渲染矩形验收桌面与 430/390/360/320px 窄屏，确认无裁切、无遮挡、无越界。

## 用户任务输入

$ARGUMENTS
