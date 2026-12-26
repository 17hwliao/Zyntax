---
name: fe-perf
description: "定位并修复首屏慢、请求瀑布、包体过大、重渲染或长列表卡顿：先建立测量基线，再按 CRITICAL→LOW 优先级选读对应专项规则并复测。"
argument-hint: "<慢页面、路由或性能现象>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-perf — 性能排查与优化 · 测量优先 + 分级规则

当前任务通过 `/fe-perf` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/performance.md`
- `~/.codex/skills/frontend-core/rules/INDEX.md`
- `~/.codex/skills/frontend-core/rules/react-performance/async-parallel-independent.md`
- `~/.codex/skills/frontend-core/rules/react-performance/bundle-conditional-lazy-load.md`
- `~/.codex/skills/frontend-core/rules/rendering-performance/render-virtualize-content-visibility.md`

## 视觉策略

- 显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。

## 场景交付门禁

1. 先用生产构建采集基线样本再动手优化，禁止在无测量证据时盲目加 memo 或拆分。
2. 按 rules/INDEX.md 中 CRITICAL → HIGH → MEDIUM 顺序只打开命中的 1–3 条规则，动态导入与并行请求必须保留异步取消/代次保护。
3. 优化后必须在同条件下复测并汇报真实数据与未验证边界，不得顺手更换页面视觉。

## 用户任务输入

$ARGUMENTS
