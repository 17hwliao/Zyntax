# Changelog

## 2026-12-27

- 新增第三个核心 Skill [`repo-facade`](skills/repo-facade/SKILL.md) `1.0.0`（自然语言默认自动触发，无需斜杠命令）：当用户提到“我的仓库升级”、“仓库升级”、“升级仓库”、“做仓库门面”或“GitHub SEO”时，由 Skill 发现与 `UserPromptSubmit` 运行时 Hook 自动路由到 6 阶段门面链路并显式抑制 `personal-frontend` 漫画视觉。
- 集成 10 维度 100 分开源仓库门面体检、Pillow + 纯标准库兜底的 `1280×640` Social Preview 与 SVG 图标渲染、双语/FAQ/防裂图 README 生成、隐私脱敏 Issue 模板、防密钥泄漏可复现发布器 `release_guard.py` 及默认 Dry-Run 的本地 Staging 与 GitHub About 同步脚本。
- 新增 `tests/test_repo_facade.py` 单元测试，覆盖端到端 100 分验收、纯标准库渲染兜底、黑帽/密钥泄漏阻断与自然语言自动路由（含误触防护与否定词拦截）。
- 使用 `repo-facade` 完成 `Zyntax` 仓库自身门面升级：补齐 `docs/assets/social-preview.png`（1280×640）、`docs/assets/readme-mark.svg`、`.github/ISSUE_TEMPLATE/` 隐私脱敏表单、`tools/release_guard.py`，并将 `README.md` 升级至 100/100 标杆级（含 `raw.githubusercontent.com` 外链、FAQ 与 English Overview）。
- 架构 Review 专项加固：抽出 `facade_rules.py` 单一规则源与 `repo_facade_hook.py` 独立路由（解除 `personal-frontend` 反向耦合）；为 `run_pipeline.py` 增加 `repo` 路径穿越防线；为 `apply_staging.ps1` 增加 `git` 退出码与分支名校验；为 `sync_github_about.ps1` / `apply_staging.ps1` 补齐 `-DryRun` 开关；为 `generate_facade.py` 新增 `--merge-readme` 非破坏性插槽合并；修复 `install.ps1` 自定义 `-SkillsRoot` 路径改写与 `__pycache__` 过滤；在 `validate.ps1` 接入 `Test-RepoFacade` 校验双份 `release_guard.py` 与 Schema 同步。

## 2026-12-26

- 新增默认 starter-pop-zine 与 folded-frame.js，支持四场景配色、像素安全盒、本地图片预览与撤销。双样板分别执行五项门禁。
- 新增动态几何批处理和异形焦点规则，专项规则从 26 条增至 28 条。/fe-ui 读取两条新规则。
- 离线评测从 8 例增至 9 例，新增折角气泡安全盒正反例。

## 2026-12-17

- personal-frontend 2.2.0 新增五项视觉静态检查和实测清单，接入 `/fe-app`、`/fe-ui`。实际交互与 320–430px 几何仍须单独验收。
- 新增八个离线评测用例，检查命令路由、反例拦截、参考解和候选输出评分。
- 新增 Python 跨平台安装器，支持四类宿主、命令模板、只读预演、冲突备份和失败回滚。
- 总校验接入评测与内置 starter 检查，Ubuntu CI 增加安装预演，README 统一中文安装指引。

## 2026-12-15

- frontend-core 1.1.0 新增七类共 26 条专项规则、六级性能影响表和按需读取索引，覆盖 React、Next.js、组件组合、渲染、Web 交互、桌面与移动宿主、原生 DOM。
- 新增分场景 `/` 命令注入体系（`/fe-app`、`/fe-core`、`/fe-perf`、`/fe-arch`、`/fe-ui`、`/fe-async`、`/fe-dom`）：基于 `commands/scenes.json` 单一事实源，提供 `scripts/build_commands.py` 命令模板生成、`scripts/zyntax_runtime_hook.py` 统一 `UserPromptSubmit` Hook 路由及 `scripts/install.ps1 -InstallCommands` 多宿主安装。
- 新增零依赖规则校验与索引生成脚本、单元测试和 Ubuntu CI。总校验统一按 UTF-8 读取，适配跨平台路径并检查 README 版本与索引同步。
- README 中 personal-frontend 版本更正为 2.1.1，视觉模板和运行时 Hook 保持原样。

## 2026-12-09

- personal-frontend 2.1.1：同步运行时门禁与视觉规范，新增零依赖 Hook 单元测试。
- frontend-core：新增 localization-and-seo.md，补全本地化与 SEO 检查边界。
- 安装器支持 Codex、Antigravity、Claude 与 Custom 目标；备份跟随目标目录。

## 2026-11-30

- 建立 Zyntax monorepo。
- 纳入 `frontend-core` 1.0.0。
- 纳入 `personal-frontend`，并升级至 2.1.0。
- 将像素网格切屏提升为强制视觉门禁，补齐覆盖、交换、揭示控制器与 CSP 安全的 starter 演示；增加异步超时代次屏障、`AbortSignal` 和遮罩期间背景 `inert` 隔离。
- 固定 `primary`、`secondary`、`ghost`、`danger`、`icon` 五类按钮，并将普通按钮与按钮式链接默认接入 `CARD_HOVER` 轻触声。
- 增加本地 `UserPromptSubmit` 运行时注入器，让个人前端任务自动读取视觉 Skill 与交付门禁。
- 增加 Windows Junction 安装和仓库结构校验脚本。
- 增加深浅主题矢量标识，按仓库展示规范重写首屏与阅读路径。
