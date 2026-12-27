<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/zyntax-mark-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/zyntax-mark-light.svg">
    <img src="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/zyntax-mark-light.svg" alt="Zyntax 前端工程、漫画分镜视觉与开源仓库门面 Skill 集合标识" width="112">
  </picture>
</p>

<h1 align="center">Zyntax｜Codex / Antigravity / Claude 前端工程核心、漫画分镜视觉与仓库门面 Skill 集合</h1>

<p align="center"><strong>工程判断、漫画分镜视觉与开源仓库产品级门面，收拢成一套解耦可复用的 Agent 能力。</strong></p>

<p align="center">面向 Codex、Antigravity 与 Claude 的开源前端工程与仓库门面 Skill 集合：内置 <code>frontend-core</code>（7 类 28 条工程规则 + 9 个离线评测）、<code>personal-frontend</code>（抽象漫画分镜非方正折边引擎 <code>folded-frame.js</code> + 按业务场景动态配色）与 <code>repo-facade</code>（自然语言说“我的仓库升级”即自动触发的 100 分门面体检、1280×640 封面与白帽 SEO 链路）。</p>

<p align="center">
  <a href="#能力"><img alt="Zyntax 3 Skills" src="https://img.shields.io/badge/Zyntax-3_skills-d93848?style=flat&amp;labelColor=080b11" /></a>
  <a href="https://github.com/17hwliao/Zyntax/actions/workflows/validate.yml"><img alt="CI Validate" src="https://github.com/17hwliao/Zyntax/actions/workflows/validate.yml/badge.svg" /></a>
  <a href="https://github.com/17hwliao/Zyntax/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/17hwliao/Zyntax?color=d93848" /></a>
  <img alt="28 Rules and 9 Evals" src="https://img.shields.io/badge/rules-28_%2B_9_evals-2563eb?style=flat&amp;labelColor=080b11" />
  <a href="#快速开始"><img alt="Python 3 Standard Library" src="https://img.shields.io/badge/Python-3_stdlib-18745a?style=flat&amp;labelColor=080b11" /></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-18745a?style=flat&amp;labelColor=080b11" /></a>
  <a href="https://github.com/17hwliao/Zyntax/issues"><img alt="Issues" src="https://img.shields.io/github/issues/17hwliao/Zyntax" /></a>
</p>

<p align="center">
  <strong><a href="#快速开始">一键安装 3 大 Skill</a></strong> &nbsp;·&nbsp;
  <a href="#能力">能力与多场景预览</a> &nbsp;·&nbsp;
  <a href="#使用边界">使用边界</a> &nbsp;·&nbsp;
  <a href="#阅读路径">阅读路径</a> &nbsp;·&nbsp;
  <a href="#faq">常见问题</a> &nbsp;·&nbsp;
  <a href="#english">English</a>
</p>

---

Zyntax 不试图封装所有前端框架，也不把审美当成工程正确性的替代品。它只固定三类最容易在长期迭代中失真的工作：真实应用中的工程行为与安全判断、个人项目里需要反复复用的漫画分镜视觉语言，以及开源仓库上线时的产品级门面与白帽 SEO 规范。

| 工程可信 | 视觉一致 | 门面可复用 |
| :--- | :--- | :--- |
| 状态归属、异步取消、竞态、表单、权限、安全、可访问性、性能与验证证据（28 条规则 + 9 离线评测）。 | 默认抽象漫画分镜非方正折边骨架，按阅读、工作台、展示、暗色创作场景动态决策配色，不锁死黑红 Neon。 | 说“我的仓库升级”自动走 100 分门面体检、1280×640 封面渲染、双语 FAQ README 与防密钥泄漏打包链路。 |

## 能力

[默认漫画样板](skills/personal-frontend/assets/starter-pop-zine/index.html)展示四个场景、双视图与本地图片撤销。[folded-frame.js](skills/personal-frontend/assets/starter/folded-frame.js)按像素绘制尖尾和折边，配色独立。原 Neon 样板仅供明确指定时参考。两个样板分别运行五项静态检查。完整工作流架构与场景配色拆解见 [工作流设计与多场景视觉指南](docs/workflow-and-scenes.md)。

| Skill | 解决的问题 | 当前版本 |
| :--- | :--- | :--- |
| [`frontend-core`](skills/frontend-core/SKILL.md) | 面向真实前端应用：先确认项目画像与数据契约，再约束状态、异步回调、表单、安全、权限、可访问性、性能和测试验收。 | `1.1.0` |
| [`personal-frontend`](skills/personal-frontend/SKILL.md) | 默认采用抽象漫画分镜造型（非方正斜切切角、网点与斜切色块背景、平行四边形控件与破框贴纸，拒绝呆板方正条条框框），明暗与配色严格按业务场景决策（不锁死明黄，黑红 Neon 仅点名可选）。保留五类按钮、多视图像素网格切屏和默认按钮轻触声。 | `2.2.0` |
| [`repo-facade`](skills/repo-facade/SKILL.md) | 面向开源 GitHub 仓库的产品级门面与白帽 SEO 自动化链路（**自然语言自动触发，无需命令**）：提到“我的仓库升级 / 仓库门面 / GitHub SEO”即默认执行 10 维度 100 分体检、`1280×640` Social Preview 与 SVG 图标渲染、双语/FAQ/防裂图 README、隐私脱敏 Issue 表单、防密钥泄漏可复现发版器与默认 Dry-Run 的本地 Staging 同步脚本。 | `1.0.0` |

### 多场景视觉预览（同骨架 × 按业务配色）

<table>
  <tr>
    <td valign="top" width="50%"><img src="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/previews/scene-01-showcase-chat.jpg" width="400" alt="Zyntax 创意展示与 AI 聊天漫画分镜多场景预览：非方正折边气泡与暖调高对比配色" /><br /><sub>创意展示 / AI 聊天（<code>showcase</code>）</sub></td>
    <td valign="top" width="50%"><img src="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/previews/scene-02-reading-kb.jpg" width="400" alt="Zyntax 长文阅读与知识库场景预览：浅纸低眩光底色与柔和漫画切角分栏" /><br /><sub>长文阅读 / 知识库（<code>reading</code>）</sub></td>
  </tr>
  <tr>
    <td valign="top" width="50%"><img src="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/previews/scene-03-workspace-table.jpg" width="400" alt="Zyntax 效率工具与数据核验后台预览：克制工具感配色与高密度状态表" /><br /><sub>效率工具 / 核验后台（<code>workspace</code>）</sub></td>
    <td valign="top" width="50%"><img src="https://raw.githubusercontent.com/17hwliao/Zyntax/main/assets/previews/scene-04-dark-studio.jpg" width="400" alt="Zyntax 暗色创作与媒体工作室场景预览：深底高聚焦画布与斜切控制条" /><br /><sub>暗色创作 / 媒体工作室（<code>studio</code>）</sub></td>
  </tr>
</table>

三者的边界是刻意分开的：

- `frontend-core` 管“状态、行为与安全是否可信”，不绑定视觉风格。
- `personal-frontend` 管“看起来与用起来是什么样”，不替代服务端权限、幂等、事务和测试。
- `repo-facade` 管“开源仓库门面、白帽 GitHub SEO、社区脱敏治理与发布校验”，本地 Staging 优先，绝不自动覆盖远端仓库，也不把漫画视觉强套到目标项目。
- 真实个人应用可以同时启用前两者；客户项目或已有设计系统只取工程核心；直接说“我的仓库升级”或“做仓库门面”时自动走 `repo-facade` 链路且抑制个人漫画视觉。

## 快速开始

使用 Git 获取源码。Windows、macOS 和 Linux 可直接用 Python 3 标准库安装，无需 PowerShell 7。若系统提供的是 `python3`，将下方 `python` 换为 `python3`。

```sh
git clone https://github.com/17hwliao/Zyntax.git
cd Zyntax
python scripts/install.py --install-commands --dry-run
python scripts/install.py --install-commands
```

| `--target` | 默认 Skill 目录 | 默认模式 | 加 `--install-commands` 后的命令位置 |
| --- | --- | --- | --- |
| `codex`（默认） | `~/.codex/skills` | Windows Junction，其他平台符号链接 | `~/.codex/prompts/fe-*.md` |
| `antigravity` | `~/.gemini/config/skills` | 复制 | 每个命令单独安装为 `fe-*/SKILL.md` |
| `claude` | `~/.claude/skills` | 复制 | `~/.claude/commands/fe-*.md` |
| `custom` | 必填 `--skills-root` | 复制 | Skill 目录旁的 `commands/fe-*.md` |

Codex 链接随仓库修改生效，也可指定 `--mode copy`。其他宿主只支持独立复制，自动改写 Skill 和命令里的宿主路径。预演会检查冲突，不写文件。已有同名目标需显式加 `--backup-existing`，原件移到 Skill 目录旁的 `skill-backups/YYYYMMDD-HHMMSS/`，安装失败时回滚。同源链接会跳过。

```sh
python scripts/install.py --target claude --install-commands
python scripts/install.py --target antigravity --install-commands
python scripts/install.py --target custom --skills-root ./my-host/skills --dry-run
```

也可使用原有的 PowerShell 7 安装器。非 Codex 宿主需显式使用 `-Mode Copy`，自定义目录使用 `-Target Custom -SkillsRoot <目录>`。

```powershell
pwsh -NoProfile -File ./scripts/install.ps1 -WhatIf
pwsh -NoProfile -File ./scripts/install.ps1 -Target Claude -Mode Copy -InstallCommands -BackupExisting
```

安装后可在 Codex 调用 `$frontend-core`、`$personal-frontend` 与 `$repo-facade`（提到“我的仓库升级”会自动路由，无需显式命令）。安装不会自动注册或信任 Hook。

### 分场景 `/` 命令注入

不同前端任务场景可通过独立 `/` 命令精确注入最小上下文，避免一次塞入全量规则或误触发个人视觉规则（完整索引见 [commands/INDEX.md](commands/INDEX.md)）：

| 命令 | 任务场景 | 注入范围 | 视觉策略 |
| :--- | :--- | :--- | :--- |
| `/fe-app` | 个人新应用 / 完整功能 | `frontend-core` + `personal-frontend` | 按用途设计，保留交互门禁 |
| `/fe-core` | 客户 / 已有设计系统 | `frontend-core`（画像、状态、异步、运行边界） | 显式禁用个人视觉覆盖 |
| `/fe-perf` | 性能排查与优化 | `performance.md` + `rules/INDEX.md` + 性能分级规则 | 禁用换肤，先测后改 |
| `/fe-arch` | 组件拆分与状态架构 | `state-and-data.md` + `component-composition/` 4 条 | 禁用换肤 |
| `/fe-ui` | 个人视觉与交互细节 | `personal-frontend` + `web-interface/` 6 条及动态几何规则 | 按用途设计，保留交互门禁 |
| `/fe-async` | 竞态、幂等与宿主冷启动 | `async-lifecycle.md` + `runtime-boundaries.md` + 宿主规则 | 禁用换肤 |
| `/fe-dom` | 原生 JS/DOM 控制台 | `frameworks.md` + `accessibility-and-input.md` + `native-dom/` 3 条 | 禁用换肤 |

支持两条生效通道（单一事实源 `commands/scenes.json`）：

1. **原生命令模板**按快速开始中的宿主规则安装，使用 Python 的 `--install-commands` 或 PowerShell 的 `-InstallCommands`。
2. **统一 `UserPromptSubmit` Hook**：`scripts/zyntax_runtime_hook.py` 拦截单个或组合命令（如 `/fe-perf /fe-async ...`）实时注入精确文件路径与视觉策略；未命中 `/` 命令时回退至 `frontend_runtime_hook.py`——优先识别自然语言“我的仓库升级 / 仓库门面 / GitHub SEO”自动路由至 `repo-facade`（并解除视觉门禁），其余个人前端任务则走 `personal-frontend` 启发式门禁。

### 本地运行时激活

`personal-frontend/scripts/frontend_runtime_hook.py` 是面向本地 Codex `UserPromptSubmit` 生命周期的注入器。遇到“我的仓库升级 / 仓库门面 / GitHub SEO”等自然语言表述时，它会自动路由到 `repo-facade` 并抑制个人漫画视觉；在个人前端任务中则提醒 Agent 加载视觉 Skill、按用途设计，并核对像素切屏、五类按钮和默认轻触声。

Hook 配置属于宿主环境，不会随 Skill 目录自动获得信任。启用后仍需在 Codex 的 Hooks 设置中审核；未启用 Hook 时，应以全局规则与 Skill 描述发现作为兜底。

## 使用边界

| 场景 | 使用方式 |
| :--- | :--- |
| 个人项目从零开始 | 先用 `frontend-core` 理清画像、数据与行为契约，再用 `personal-frontend` 组织首屏。阅读器以正文为主，批量核对工具优先显示筛选和表格，创作工具优先给画布留空间。 |
| 已有设计系统或客户品牌 | 只使用 `frontend-core`（`/fe-core`），沿用项目 tokens 与组件，不套用个人漫画视觉或黑红 Neon。 |
| 开源仓库门面升级与 SEO | 直接说“我的仓库升级”，默认自动触发 `repo-facade`：先体检打分，再本地生成 `staging/<repo>/` 与 `1280×640` 封面并过门禁，未获授权绝不推送远端。 |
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
| 代码级改造与性能排查 | [专项规则索引](skills/frontend-core/rules/INDEX.md) · 7 类 28 条，按技术栈、症状与影响选读 1–3 条 |
| 性能与测试证据 | [performance](skills/frontend-core/references/performance.md) · [testing-and-verification](skills/frontend-core/references/testing-and-verification.md) |
| 国际化、格式化与 SEO | [localization-and-seo](skills/frontend-core/references/localization-and-seo.md) |
| 按任务选择视觉方向 | [visual-style](skills/personal-frontend/references/visual-style.md) · [components](skills/personal-frontend/references/components.md) |
| 路由与强制像素切屏 | [transitions](skills/personal-frontend/references/transitions.md) |
| 布局、动效与按钮音效 | [layouts](skills/personal-frontend/references/layouts.md) · [button-sound](skills/personal-frontend/references/button-sound.md) |
| 开源仓库门面与白帽 SEO | [repo-facade](skills/repo-facade/SKILL.md) · [facade-checklist](skills/repo-facade/references/facade-checklist.md) |

## 验证

仓库校验使用 Python 3 标准库与 PowerShell。Windows PowerShell 5.1 可将 `pwsh` 换为 `powershell`，只有 `python3` 的环境用它运行下列 Python 命令。

```powershell
python ./scripts/build_rule_index.py --check
python ./scripts/build_commands.py --check
python -B ./scripts/run_evals.py --check
python -B ./skills/personal-frontend/scripts/check_visual_gate.py --target ./skills/personal-frontend/assets/starter --tokens ./skills/personal-frontend/assets/tokens.css
python -B ./skills/personal-frontend/scripts/check_visual_gate.py --target ./skills/personal-frontend/assets/starter-pop-zine --tokens ./skills/personal-frontend/assets/tokens-pop-zine.css
pwsh -NoProfile -File ./scripts/validate.ps1
python -B -m unittest discover -s tests -p "test_*.py" -v
python -B ./tools/release_guard.py --root . --name zyntax --version v2.2.0 --include skills commands scripts docs assets README.md LICENSE skills.json --scan-only
```

总校验核对清单、Skill 目录、README 能力表、SKILL.md 名称与版本、Apache-2.0 声明及独立许可证、Agent 元数据和 Markdown 相对链接，并检查规则格式和索引字节是否同步。总校验还覆盖命令同步、[九个离线评测用例](evals/README.md)与[五项视觉初筛](skills/personal-frontend/references/visual-gate-checklist.md)。提交到 main 或向 main 提交 PR 时，Ubuntu 与 Windows CI 运行总校验、安装预演与全部 76 项单元测试。

用 `python scripts/run_evals.py --list` 查看用例，使用 `python scripts/run_evals.py --grade candidate.js --case async-race-stale-response --json` 评分。评分只检查文本特征。视觉脚本可指定外部源码目录，单视图可加 `--single-view`。静态检查不能替代交互、安全与 320–430px 真机几何验收。

改动规则元数据或增删规则后，运行 `python ./scripts/build_rule_index.py --write` 重新生成索引，再运行上面的检查。省略模式时默认只读，规则和索引均使用无 BOM 的 UTF-8 与 LF 换行。

<a id="faq"></a>

## 常见问题（FAQ）

**Zyntax 现在还会默认生成黑红 Neon 风格页面吗？**

不会。自 `personal-frontend 2.2.0` 起，视觉骨架（抽象漫画分镜非方正折边轮廓与 `folded-frame.js`）与业务配色彻底解耦；明暗与色彩按阅读、工作台、展示、暗色工作室等业务场景自动决策，黑红 Neon 仅在用户明确点名或延续既有 Neon 项目时启用。

**如何触发 Zyntax 内置的开源仓库升级与白帽 SEO 链路？**

无需输入斜杠命令，直接在对话里说“我的仓库升级”、“给当前仓库做门面升级”或“优化仓库 SEO”即可默认自动触发 `repo-facade` 链路。它会自动抑制个人漫画视觉，先在本地 `staging/<repo>/` 生成 README、1280×640 Social Preview、脱敏 Issue 表单与 `release_guard.py` 并通过门禁校验，未获授权绝不推送远端。

**开发企业后台或客户项目时可以直接用 Zyntax 吗？**

可以，直接使用 `frontend-core` 或 `/fe-core` 即可。它只注入项目画像、状态归属、异步竞态、幂等、权限安全、性能与可访问性工程规范，显式禁止套用任何个人漫画视觉模板。

**Zyntax 支持哪些 AI Coding Agent 宿主？**

原生支持 Codex（默认 Junction/符号链接）、Antigravity（`~/.gemini/config/skills`）与 Claude（`~/.claude/skills`），也支持 `--target custom --skills-root <目录>`。仅依赖 Python 3 标准库，自动完成宿主路径改写、冲突备份与失败回滚。

## 维护

- `main` 是唯一长期集成分支，同时承载三个 Skill，避免工程、视觉与仓库门面约束分开漂移。
- 日常改动使用短分支，例如 `core/async-cancellation`、`visual/mobile-table`、`facade/seo-audit`。
- 版本号在 `skills.json` 与各自 `SKILL.md` 中同步维护；三个 Skill 独立演进。
- 版本标签采用 `frontend-core-vX.Y.Z`、`personal-frontend-vX.Y.Z` 与 `repo-facade-vX.Y.Z` 命名，随对应 GitHub Release 独立发布，打包前可运行 `tools/release_guard.py` 做防密钥泄漏扫描并生成 `SHA256SUMS.txt`。

```text
Zyntax/
├─ assets/                 深浅主题仓库标识与 previews/ 多场景样图
├─ docs/                   工作流指南与 docs/assets/（1280×640 Social Preview & SVG Mark）
├─ commands/               scenes.json、INDEX.md 与七类 /fe-* 命令模板
├─ evals/                  评测说明与 cases/ 九个正反例
├─ skills/
│  ├─ frontend-core/       工程规则与参考（7 类 28 条规则）
│  │  ├─ SKILL.md          按任务选择读取路径
│  │  ├─ references/       工程原则与运行边界
│  │  └─ rules/            INDEX.md 与七类专项规则
│  ├─ personal-frontend/   漫画分镜视觉模板与本地资产
│  │  ├─ references/       视觉规范与 visual-gate-checklist.md
│  │  └─ scripts/          check_visual_gate.py 与本地 Hook
│  └─ repo-facade/         开源仓库升级与白帽 SEO 链路（自然语言默认自动触发）
│     ├─ references/       10 维度 100 分体检清单与白帽 SEO 规范
│     ├─ schemas/          profile.schema.json 声明式仓库配置契约
│     ├─ templates/        release_guard.py 防泄漏可复现发布打包器
│     └─ scripts/          体检、封面渲染、Staging 生成、门禁与安全同步脚本
├─ scripts/                install.py、install.ps1、run_evals.py、总校验、索引、命令与 Hook
├─ tools/                  release_guard.py 防密钥泄漏与 SHA256SUMS 打包校验脚本
├─ tests/                  Hook、规则、命令、评测、安装、门面与视觉门禁单元测试
├─ .github/
│  ├─ workflows/           validate.yml 双平台持续集成
│  └─ ISSUE_TEMPLATE/      隐私脱敏 Bug 表单与文档导流配置
├─ skills.json             Skill 清单与版本
├─ CHANGELOG.md
├─ LICENSE
└─ README.md
```

<a id="english"></a>

## English Overview

**Zyntax** is an Apache-2.0 open-source collection of **3 decoupled Agent Skills** for **Codex, Antigravity, and Claude**:

- **`frontend-core` (`1.1.0`)**: 28 tiered engineering rules and 9 offline evals covering state ownership, async cancellation & race safety, idempotent writes, security & permissions, accessibility, and performance. Strictly neutral toward existing design systems.
- **`personal-frontend` (`2.2.0`)**: Directional folded manga-zine UI grammar (`folded-frame.js`) paired with scenario-driven color palettes (never locked to black-red Neon), 5 semantic button classes, pixel-grid view transitions, and a 5-check static visual gate.
- **`repo-facade` (`1.0.0`)**: Natural-language triggered GitHub repository facade and white-hat SEO pipeline featuring 100-point audits, `1280×640` Open Graph social previews, bilingual FAQ READMEs, privacy-checked Issue templates, and leak-scanning deterministic release packaging.

Install across hosts with Python 3 standard library via `python scripts/install.py --install-commands`.

## 许可

Copyright (C) 2026 17hwliao.

本仓库及三个 Skill 均以 **Apache License 2.0 (`Apache-2.0`)** 发布。完整许可证见根目录 [LICENSE](LICENSE)；每个 Skill 目录保留独立 SPDX 声明与许可入口。分发修改版本时，请附上许可证，保留适用的版权和归属声明，并在修改过的文件中注明变更。第三方组件沿用各自的许可。
