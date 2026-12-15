<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/zyntax-mark-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/zyntax-mark-light.svg">
    <img src="assets/zyntax-mark-light.svg" alt="Zyntax" width="112">
  </picture>
</p>

<h1 align="center">Zyntax</h1>

<p align="center"><strong>工程判断与视觉表达，收拢成一套可复用的前端能力。</strong></p>

<p align="center">面向 Codex 的个人前端 Skill 集合：以工程核心守住真实应用的状态、异步与安全边界，以黑红 Neon 模板固定个人项目的视觉表达。</p>

<p align="center">
  <a href="#能力"><img alt="Two Codex skills" src="https://img.shields.io/badge/Codex-2_skills-e63946?style=flat&amp;labelColor=080b11" /></a>
  <a href="#快速开始"><img alt="PowerShell 7 or later" src="https://img.shields.io/badge/PowerShell-7%2B-e63946?style=flat&amp;labelColor=080b11" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-e63946?style=flat&amp;labelColor=080b11" /></a>
</p>

<p align="center">
  <a href="#能力">能力</a> &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp;
  <a href="#使用边界">使用边界</a> &nbsp;·&nbsp;
  <a href="#阅读路径">阅读路径</a> &nbsp;·&nbsp;
  <a href="#维护">维护</a> &nbsp;·&nbsp;
  <a href="#许可">许可</a>
</p>

---

Zyntax 不试图封装所有前端框架，也不把审美当成工程正确性的替代品。它只固定两类最容易在长期迭代中失真的工作：真实应用中的行为与安全判断，以及个人项目里需要反复复用的视觉语言。

| 工程可信 | 视觉一致 | 有界维护 |
| :--- | :--- | :--- |
| 状态归属、异步取消、竞态、表单、权限、安全、可访问性、性能与验证证据。 | 黑红 Neon、Bento 主次、像素轮廓、细网格、组件契约、动效与按钮音效。 | 两个 Skill 独立版本、同一历史维护；客户品牌与既有设计系统不被个人模板覆盖。 |

## 能力

| Skill | 解决的问题 | 当前版本 |
| :--- | :--- | :--- |
| [`frontend-core`](skills/frontend-core/SKILL.md) | 面向真实前端应用：先确认项目画像与数据契约，再约束状态、异步回调、表单、安全、权限、可访问性、性能和测试验收。 | `1.1.0` |
| [`personal-frontend`](skills/personal-frontend/SKILL.md) | 面向个人项目：以黑红 Neon 为默认，提供语义 tokens、Bento 布局、五类按钮、强制像素网格切屏、动效和固定按钮轻触声。 | `2.1.1` |

两者的边界是刻意分开的：

- `frontend-core` 管“状态、行为与安全是否可信”，不绑定视觉风格。
- `personal-frontend` 管“看起来与用起来是什么样”，不替代服务端权限、幂等、事务和测试。
- 真实个人应用可以同时启用两者；客户项目或已有设计系统只取工程核心，不强行套用个人视觉。

## 快速开始

需要 Git 与 PowerShell 7。安装脚本默认在 Windows 上使用 Junction，把两个 Skill 链接到 `~/.codex/skills`；仓库中的后续修改会直接生效。

```powershell
git clone https://github.com/17hwliao/Zyntax.git
Set-Location .\Zyntax

# 先预览将执行的操作
pwsh -NoProfile -File .\scripts\install.ps1 -WhatIf

# 同名 Skill 已存在时，备份后再安装
pwsh -NoProfile -File .\scripts\install.ps1 -BackupExisting
```

已有目录会被移动到 `~/.codex/skill-backups/<时间戳>/`，脚本不会静默覆盖或删除。其他平台或只需要普通副本时：

```powershell
pwsh -NoProfile -File .\scripts\install.ps1 -Mode Copy -BackupExisting
```

安装后可在 Codex 中分别调用 `$frontend-core` 与 `$personal-frontend`。本仓库当前采用源码分发，不提供 Release 安装包；本地 Skill 安装与仓库校验是两件独立的事。

### 分场景 `/` 命令注入

不同前端任务场景可通过独立 `/` 命令精确注入最小上下文，避免一次塞入全量规则或误触发黑红 Neon 视觉模板（完整索引见 [commands/INDEX.md](commands/INDEX.md)）：

| 命令 | 任务场景 | 注入范围 | 视觉策略 |
| :--- | :--- | :--- | :--- |
| `/fe-app` | 个人新应用 / 完整功能 | `frontend-core` + `personal-frontend` | 强制个人视觉门禁 |
| `/fe-core` | 客户 / 已有设计系统 | `frontend-core`（画像、状态、异步、运行边界） | 显式禁用个人视觉覆盖 |
| `/fe-perf` | 性能排查与优化 | `performance.md` + `rules/INDEX.md` + 性能分级规则 | 禁用换肤，先测后改 |
| `/fe-arch` | 组件拆分与状态架构 | `state-and-data.md` + `component-composition/` 4 条 | 禁用换肤 |
| `/fe-ui` | 个人视觉与交互细节 | `personal-frontend` + `web-interface/` 5 条 | 强制个人视觉门禁 |
| `/fe-async` | 竞态、幂等与宿主冷启动 | `async-lifecycle.md` + `runtime-boundaries.md` + 宿主规则 | 禁用换肤 |
| `/fe-dom` | 原生 JS/DOM 控制台 | `frameworks.md` + `accessibility-and-input.md` + `native-dom/` 3 条 | 禁用换肤 |

支持两条生效通道（单一事实源 `commands/scenes.json`）：

1. **原生 `/` 命令模板**：在 `install.ps1` 中附加 `-InstallCommands`（例如 `pwsh -NoProfile -File .\scripts\install.ps1 -Target Antigravity -Mode Copy -BackupExisting -InstallCommands`），自动按目标宿主安装至 `~/.codex/prompts/`、`~/.claude/commands/` 或 `~/.gemini/config/skills/fe-*/SKILL.md`。
2. **统一 `UserPromptSubmit` Hook**：`scripts/zyntax_runtime_hook.py` 拦截单个或组合命令（如 `/fe-perf /fe-async ...`）实时注入精确文件路径与视觉策略，未命中 `/` 命令时自动回退至 `personal-frontend` 既有启发式门禁。

### 本地运行时激活

`personal-frontend/scripts/frontend_runtime_hook.py` 是面向本地 Codex `UserPromptSubmit` 生命周期的注入器。它只在个人前端任务中提醒 Agent 加载视觉 Skill，并检查像素切屏、五类按钮和默认轻触声。

Hook 配置属于宿主环境，不会随 Skill 目录自动获得信任。启用后仍需在 Codex 的 Hooks 设置中审核；未启用 Hook 时，应以全局 `AGENTS.md` 的个人前端规则作为兜底。

## 使用边界

| 场景 | 使用方式 |
| :--- | :--- |
| 个人项目从零开始 | 先用 `frontend-core` 理清画像、数据与行为契约，再用 `personal-frontend` 落视觉层。 |
| 已有设计系统或客户品牌 | 只使用 `frontend-core`，沿用项目 tokens 与组件，不套用黑红 Neon。 |
| 纯视觉原型 | 使用 `personal-frontend`；演示数据、未保存和未连接状态必须明确标注。 |
| 登录、权限、支付、删除、长任务 | 以 `frontend-core` 的服务端边界、幂等、结果不明和恢复策略为准。 |
| 回调、竞态、取消、事件总线 | 读取异步与生命周期参考，给每个异步回调明确归属、身份和清理路径。 |
| 动效、音效与交互反馈 | 由 `personal-frontend` 提供视觉反馈，不得替代文本状态、保存确认或错误提示。 |

## 阅读路径

入口保持精简，细节按任务读取，避免把所有规则一次塞进上下文。

| 主题 | 入口 |
| :--- | :--- |
| 项目画像、状态与数据归属 | [project-profile](skills/frontend-core/references/project-profile.md) · [state-and-data](skills/frontend-core/references/state-and-data.md) |
| 异步、竞态、取消与生命周期 | [async-lifecycle](skills/frontend-core/references/async-lifecycle.md) · [runtime-boundaries](skills/frontend-core/references/runtime-boundaries.md) |
| 表单、校验与可访问性 | [forms-and-validation](skills/frontend-core/references/forms-and-validation.md) · [accessibility-and-input](skills/frontend-core/references/accessibility-and-input.md) |
| 安全、权限与 API 契约 | [security-and-permissions](skills/frontend-core/references/security-and-permissions.md) · [api-contract](skills/frontend-core/references/api-contract.md) |
| 代码级改造与性能排查 | [专项规则索引](skills/frontend-core/rules/INDEX.md) · 7 类 26 条，按技术栈、症状与影响选读 1–3 条 |
| 性能与测试证据 | [performance](skills/frontend-core/references/performance.md) · [testing-and-verification](skills/frontend-core/references/testing-and-verification.md) |
| 国际化、格式化与 SEO | [localization-and-seo](skills/frontend-core/references/localization-and-seo.md) |
| 黑红 Neon 视觉语言 | [visual-style](skills/personal-frontend/references/visual-style.md) · [components](skills/personal-frontend/references/components.md) |
| 路由与强制像素切屏 | [transitions](skills/personal-frontend/references/transitions.md) |
| 布局、动效与按钮音效 | [layouts](skills/personal-frontend/references/layouts.md) · [button-sound](skills/personal-frontend/references/button-sound.md) |

## 验证

仓库校验使用 Python 3 标准库与 PowerShell。Windows PowerShell 5.1 可将 `pwsh` 换为 `powershell`，只有 `python3` 的环境用它运行下列 Python 命令。

```powershell
python ./scripts/build_rule_index.py --check
python ./scripts/build_commands.py --check
pwsh -NoProfile -File ./scripts/validate.ps1
python -B -m unittest discover -s tests -p "test_*.py" -v
```

总校验核对清单、Skill 目录、README 能力表、SKILL.md 名称与版本、Apache-2.0 声明及独立许可证、Agent 元数据和 Markdown 相对链接，并检查规则格式和索引字节是否同步。提交到 main 或向 main 提交 PR 时，CI 在 Ubuntu 运行总校验与单元测试。

改动规则元数据或增删规则后，运行 `python ./scripts/build_rule_index.py --write` 重新生成索引，再运行上面的检查。省略模式时默认只读，规则和索引均使用无 BOM 的 UTF-8 与 LF 换行。

## 维护

- `main` 是唯一长期集成分支，同时承载两个 Skill，避免视觉与工程约束分开漂移。
- 日常改动使用短分支，例如 `core/async-cancellation`、`visual/mobile-table`。
- 版本号在 `skills.json` 与各自 `SKILL.md` 中同步维护；两个 Skill 独立演进。
- 版本标签预留为 `frontend-core-vX.Y.Z` 与 `personal-frontend-vX.Y.Z`。当前未创建 Release 或远端版本标签，README 不把计划写成已发布。
- 不建立长期 `frontend-core` / `personal-frontend` 双主分支；两个 Skill 需要在同一工作区一起验证。

```text
Zyntax/
├─ assets/                 深浅主题仓库标识
├─ commands/               scenes.json、INDEX.md 与七类 /fe-* 命令模板
├─ skills/
│  ├─ frontend-core/       工程规则与参考
│  │  ├─ SKILL.md          按任务选择读取路径
│  │  ├─ references/       工程原则与运行边界
│  │  └─ rules/            INDEX.md 与七类专项规则
│  └─ personal-frontend/   视觉模板与本地资产
├─ scripts/                安装、总校验、规则索引、命令生成与统一 Hook
├─ tests/                  Hook、规则索引与命令注入单元测试
├─ .github/workflows/      validate.yml 持续集成
├─ skills.json             Skill 清单与版本
├─ CHANGELOG.md
├─ LICENSE
└─ README.md
```

## 许可

Copyright (C) 2026 17hwliao.

本仓库及两个 Skill 均以 **Apache License 2.0 (`Apache-2.0`)** 发布。完整许可证见根目录 [LICENSE](LICENSE)；每个 Skill 目录保留独立 SPDX 声明与许可入口。分发修改版本时，分发时请附上许可证，保留适用的版权和归属声明，并在修改过的文件中注明变更。第三方组件沿用各自的许可。

## Host targets

`scripts/install.ps1 -Target Codex` keeps the default Codex Junction behavior.
Use `-Target Antigravity -Mode Copy` or `-Target Claude -Mode Copy` for independent
copies in `~/.gemini/config/skills` or `~/.claude/skills`.
`-Target Custom -SkillsRoot <directory> -Mode Copy` uses an explicit host skills root.
Backups are stored beside the chosen skills root in `skill-backups/<timestamp>`.
Existing targets require `-BackupExisting`; copying does not register host hooks.
