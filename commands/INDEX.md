<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->
# Zyntax 分场景 `/` 命令注入索引

根据当前任务场景输入对应 `/` 命令，仅注入该场景真正需要的 Skill、参考与专项规则，避免全量上下文膨胀或误触发个人视觉模板。

## 场景命令总览

| 命令 | 场景 | 注入 Skill | 视觉门禁 | 模板 |
| --- | --- | --- | --- | --- |
| `/fe-app` | 个人新应用 · 工程与界面设计 | `frontend-core` + `personal-frontend` | 按用途设计，保留交互门禁 | [`prompts/fe-app.md`](prompts/fe-app.md) |
| `/fe-core` | 企业 / 客户 / 已有设计系统 · 纯工程核心 | `frontend-core` | 禁用个人视觉覆盖 | [`prompts/fe-core.md`](prompts/fe-core.md) |
| `/fe-perf` | 性能排查与优化 · 测量优先 + 分级规则 | `frontend-core` | 禁用个人视觉覆盖 | [`prompts/fe-perf.md`](prompts/fe-perf.md) |
| `/fe-arch` | 组件组合与状态架构重构 | `frontend-core` | 禁用个人视觉覆盖 | [`prompts/fe-arch.md`](prompts/fe-arch.md) |
| `/fe-ui` | 个人视觉改版与 Web 界面工程细节打磨 | `personal-frontend` + `frontend-core` | 按用途设计，保留交互门禁 | [`prompts/fe-ui.md`](prompts/fe-ui.md) |
| `/fe-async` | 异步竞态、写入幂等与宿主生命周期安全 | `frontend-core` | 禁用个人视觉覆盖 | [`prompts/fe-async.md`](prompts/fe-async.md) |
| `/fe-dom` | 原生 JS / DOM 管理控制台专项 | `frontend-core` | 禁用个人视觉覆盖 | [`prompts/fe-dom.md`](prompts/fe-dom.md) |

## 两条生效通道

1. **原生 `/` 命令模板**（`commands/prompts/fe-*.md`）：通过 `python scripts/install.py --install-commands` 安装，使用 `--target` 指定宿主（Codex → `~/.codex/prompts/`、Claude Code → `~/.claude/commands/`、Antigravity → `~/.gemini/config/skills/fe-*/SKILL.md`）。
2. **运行时 Hook 注入器**（`scripts/zyntax_runtime_hook.py`）：挂接 `UserPromptSubmit` 生命周期，拦截单个或多个组合命令（如 `/fe-perf /fe-async ...`），实时注入精确文件路径与视觉开关，并在无 `/` 命令时回退到 `personal-frontend` 既有自动门禁。

## 维护

修改 `commands/scenes.json` 后运行：

```powershell
python ./scripts/build_commands.py --write
python ./scripts/build_commands.py --check
```
