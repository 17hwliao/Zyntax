---
name: repo-facade
description: "当用户说“我的仓库升级”、“仓库升级”、“升级仓库”、“优化/改造 GitHub 仓库”、“做仓库门面”、“开源门面”、“仓库 SEO”或“优化 README/Topics/Social Preview 封面图”时默认自动触发本链路（无需斜杠命令）：执行 10 维度 100 分门面体检、渲染 1280×640 Social Preview 与 SVG 图标、生成双语/FAQ/防裂图 README、隐私脱敏 Issue 模板、防密钥泄漏发布器及默认 Dry-Run 的本地 Staging 同步脚本。不替代项目业务代码，未获授权不推送远端。"
metadata:
  version: "1.0.0"
license: "Apache-2.0"
---

# 开源仓库产品级门面与白帽 SEO 链路（repo-facade）

将任意开源仓库升级为类似 `17hwliao/zhihuishu` 的产品级门面，覆盖 **白帽 GitHub SEO 可发现性**、**首屏视觉与直达转化** 以及 **工程信任基建（脱敏 Issue 表单、防 Key 泄漏扫描与 SHA-256 可复现发版）**。

本 Skill **不依赖斜杠命令**，通过自然语言默认自动触发：只要用户提到“我的仓库升级”、“仓库升级”、“升级仓库”、“做仓库门面”、“仓库 SEO”等表述，即自动走本 6 阶段链路（同时显式抑制 `personal-frontend` 个人漫画视觉，不把漫画风格强套到开源仓库门面）。

本 Skill 聚焦“仓库门面、文档架构与发布治理”，与 `frontend-core`（前端工程）和 `personal-frontend`（个人应用界面）边界清晰分离，严格尊重目标仓库原有产品定位与合规声明。

## 核心红线

1. **只做白帽 SEO**：禁止隐藏 HTML（`display:none`、`font-size:0`）、长注释堆砌热词或与仓库无关的虚假 Topics。所有关键词必须真实对应项目能力。
2. **本地 Staging 优先，绝不私自推远端**：生成产物默认全部输出到 `staging/<repo>/`，远端元数据同步与本地分支套用脚本默认 Dry-Run，须人工审阅并显式传 `-Apply` 后再执行。
3. **强制防凭据泄漏**：门禁脚本（`scripts/verify_facade.py`）与发版脚本（`templates/release_guard.py`）强制拦截 `sk-*`、`ghp_*`、`github_pat_*`、`AIza*` 与私钥块。
4. **保留真实边界与合规声明**：不删改已有 `DISCLAIMER.md`、`LICENSE` 或真实限制说明，不虚构未发布版本号或不存在的下载链接。

## 6 阶段标准化工作流

详见 [门面体检标准与操作清单](references/facade-checklist.md) 与 [Profile Schema](schemas/profile.schema.json)。

```text
[1] 体检打分    scripts/audit_repo.py        -> 10 维度 100 分体检报告（单仓或全账号快照）
[2] 声明配置    profiles/<repo>.json         -> 品牌色 / 20 Topics / 卖点表 / FAQ / English Overview
[3] 视觉渲染    scripts/render_assets.py     -> 1280×640 social-preview.png + 96×96 readme-mark.svg
[4] 门面生成    scripts/generate_facade.py   -> staging/<repo>/ 完整本地产物包
[5] 质量门禁    scripts/verify_facade.py     -> 白帽 SEO / 图片尺寸 / alt 语义 / 密钥泄漏校验
[6] 安全同步    scripts/sync_github_about.ps1 + scripts/apply_staging.ps1（默认 Dry-Run）
```

### 常用命令

以下命令在 Skill 目录或指定工作目录执行（纯 Python 3 标准库即可完整运行与验收；安装 Pillow 时自动启用 2x 超采样中英高清封面渲染）：

```powershell
# 1. 全账号元数据体检或单仓 100 分深度体检
python ~/.codex/skills/repo-facade/scripts/audit_repo.py --snapshot repos.json --out-md reports/audit.md

# 2. 从声明式 Profile 一键生成 Staging 产物 + 质量门禁 + 100 分验收
python ~/.codex/skills/repo-facade/scripts/run_pipeline.py --profile profiles/MyRepo.json --out-root ./facade-work

# 3. 预演同步 GitHub About（简介 / Homepage / 20 Topics，传 -Apply 才执行）
powershell -File ~/.codex/skills/repo-facade/scripts/sync_github_about.ps1 -Metadata ./facade-work/staging/MyRepo/ABOUT_METADATA.json

# 4. 预演将 Staging 产物套用到本地仓库独立分支 chore/repo-facade
powershell -File ~/.codex/skills/repo-facade/scripts/apply_staging.ps1 -Staging ./facade-work/staging/MyRepo -TargetRepo C:\path\to\MyRepo
```

## 交付清单

每次完成一个仓库的门面生成，至少核对并交付：

- `README.md`：首屏 Logo + H1 + Badges + 首段关键词钩子 + CTA 导航 + 预览图（`raw.githubusercontent.com` 绝对外链 + 语义 `alt`）+ 核心亮点表 + 快速上手 + `## 常见问题（FAQ）`（≥3 个自然问句）+ `## English Overview`。
- `docs/assets/social-preview.png`（精确 `1280×640`）与 `docs/assets/readme-mark.svg`。
- `.github/ISSUE_TEMPLATE/bug_report.yml`（含强制 API Key / 隐私脱敏复选框）与 `config.yml`。
- `tools/release_guard.py`（防密钥泄漏 + 固定时间戳可复现 ZIP + 双层 `SHA256SUMS.txt`）。
- `ABOUT_METADATA.json` 与 `ABOUT_COPYPASTE.md`（≤350 字符简介、Homepage、16–20 个合规 Topics 及 Social Preview 上传指引）。
