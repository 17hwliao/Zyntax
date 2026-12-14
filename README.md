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
| [`frontend-core`](skills/frontend-core/SKILL.md) | 面向真实前端应用：先确认项目画像与数据契约，再约束状态、异步回调、表单、安全、权限、可访问性、性能和测试验收。 | `1.0.0` |
| [`personal-frontend`](skills/personal-frontend/SKILL.md) | 面向个人项目：以黑红 Neon 为默认，提供语义 tokens、Bento 布局、五类按钮、强制像素网格切屏、动效和固定按钮轻触声。 | `2.1.0` |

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
| 性能与测试证据 | [performance](skills/frontend-core/references/performance.md) · [testing-and-verification](skills/frontend-core/references/testing-and-verification.md) |
| 国际化、格式化与 SEO | [localization-and-seo](skills/frontend-core/references/localization-and-seo.md) |
| 黑红 Neon 视觉语言 | [visual-style](skills/personal-frontend/references/visual-style.md) · [components](skills/personal-frontend/references/components.md) |
| 路由与强制像素切屏 | [transitions](skills/personal-frontend/references/transitions.md) |
| 布局、动效与按钮音效 | [layouts](skills/personal-frontend/references/layouts.md) · [button-sound](skills/personal-frontend/references/button-sound.md) |

## 验证

```powershell
pwsh -NoProfile -File .\scripts\validate.ps1
```

校验内容包括：清单与目录一致、`SKILL.md` 名称和版本匹配、Apache-2.0 声明与独立许可证存在、Agent 元数据必要字段存在，以及 Skill 内所有 Markdown 相对资源可解析。

## 维护

- `main` 是唯一长期集成分支，同时承载两个 Skill，避免视觉与工程约束分开漂移。
- 日常改动使用短分支，例如 `core/async-cancellation`、`visual/mobile-table`。
- 版本号在 `skills.json` 与各自 `SKILL.md` 中同步维护；两个 Skill 独立演进。
- 版本标签预留为 `frontend-core-vX.Y.Z` 与 `personal-frontend-vX.Y.Z`。当前未创建 Release 或远端版本标签，README 不把计划写成已发布。
- 不建立长期 `frontend-core` / `personal-frontend` 双主分支；两个 Skill 需要在同一工作区一起验证。

```text
Zyntax/
├─ assets/                 深浅主题仓库标识
├─ skills/
│  ├─ frontend-core/       工程规则与参考
│  └─ personal-frontend/   视觉模板与本地资产
├─ scripts/                安装与校验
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
