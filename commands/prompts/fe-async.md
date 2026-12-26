---
name: fe-async
description: "修复搜索竞态、重复提交、超时结果不明、权限边界及 Electron/Capacitor 冷启动与恢复初始化覆盖问题。"
argument-hint: "<请求链路、表单提交或宿主生命周期问题>"
---

<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# /fe-async — 异步竞态、写入幂等与宿主生命周期安全

当前任务通过 `/fe-async` 激活 Zyntax 场景注入（涉及 Skill：`frontend-core`）。

## 必读上下文（按顺序读取）

- `~/.codex/skills/frontend-core/SKILL.md`
- `~/.codex/skills/frontend-core/references/async-lifecycle.md`
- `~/.codex/skills/frontend-core/references/runtime-boundaries.md`
- `~/.codex/skills/frontend-core/references/security-and-permissions.md`
- `~/.codex/skills/frontend-core/rules/react-performance/async-parallel-independent.md`
- `~/.codex/skills/frontend-core/rules/desktop-mobile-runtime/host-lifecycle-init-race.md`
- `~/.codex/skills/frontend-core/rules/desktop-mobile-runtime/host-ipc-batch-and-backpressure.md`

## 视觉策略

- 显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。

## 场景交付门禁

1. 每个异步回调（成功、错误、finally）都必须受查询身份、代次号或 AbortController 保护，旧响应绝不覆盖新视图。
2. 写入操作须防重复提交；超时/断网等结果不明状态禁止自动重放，仅在明确幂等契约下核实。
3. 必须使用乱序返回、失败注入或提前卸载用例验证修复，禁止仅凭单次顺序成功宣称可靠。

## 用户任务输入

$ARGUMENTS
