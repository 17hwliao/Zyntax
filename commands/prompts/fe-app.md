---
name: fe-app
description: "构建个人前端应用或完整功能，按核心任务设计首屏、导航和操作区，遵循工程与交互规范。"
argument-hint: "<功能目标或页面描述>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-app — 个人新应用 · 工程与界面设计

当前任务通过 `/fe-app` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`, `personal-frontend`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/project-profile.md`
- `~/.codex/skills/frontend-core/references/state-and-data.md`
- `~/.codex/skills/frontend-core/references/async-lifecycle.md`
- `~/.codex/skills/personal-frontend/SKILL.md`
- `~/.codex/skills/personal-frontend/references/visual-style.md`
- `~/.codex/skills/personal-frontend/references/components.md`
- `~/.codex/skills/personal-frontend/references/layouts.md`
- `~/.codex/skills/personal-frontend/references/transitions.md`
- `~/.codex/skills/personal-frontend/references/visual-gate-checklist.md`

## 视觉策略

- 先尊重用户指定风格和既有设计，局部修复不换肤。新建个人界面默认采用抽象漫画分镜造型（有指向尖尾与折来折去的不规则折面轮廓、网点折线背景、斜切控件，拒绝呆板方正条条框框，不用毛玻璃与辉光），再按用途选择明暗、布局、排版、密度和配色，不锁死明黄撞色。仅在明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格。其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。启用 `personal-frontend` 强制视觉交付门禁（多视图像素网格遮罩切屏跟随项目底色（覆盖→交换→揭示）、primary/secondary/ghost/danger/icon 五类按钮、默认 `CARD_HOVER` 轻触声、桌面与 320–430px 实际矩形验收）。

## 场景交付门禁

1. 先确认项目画像、数据归属与查询身份，再落视觉层，不得用视觉反馈替代真实保存与错误状态。
2. 以核心任务确定首屏内容、导航与主要操作的位置。去掉品牌色和装饰后，用户仍应能认出用途。
3. 完成桌面与 320–430px 窄屏实际渲染矩形检查，以及关键读写路径的真实验证。

## 用户任务输入

$ARGUMENTS
