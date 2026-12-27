# 开源仓库产品级门面体检标准与白帽 SEO 清单

对标 `17hwliao/zhihuishu` 标杆仓的 **10 维度 100 分** 量化验收口径。

## 10 维度评分表

| 维度 | 满分 | 合格线 | 检查要点 |
| :--- | :---: | :---: | :--- |
| 1. Description 关键词密度 | 10 | 8 | 45–260 字符（GitHub 上限 350），前置核心品类搜索词与 3–4 个真实特性卖点 |
| 2. GitHub Topics 关键词矩阵 | 15 | 12 | 16–20 个合规小写 slug（GitHub 上限 20），覆盖品牌/拼音、英文功能、运行时生态与技术栈 |
| 3. Homepage / Release 直链 | 5 | 5 | 指向 `releases/latest`、在线文档站或可访问的演示地址 |
| 4. README 首屏转化区 | 15 | 12 | 顶部 SVG 标识 + 清晰 H1 + ≥3 个 Shields.io 徽章 + 高信息密度首段 + 安装/导航 CTA |
| 5. 视觉资产与 `alt` 语义 | 15 | 12 | 精确 `1280×640` `docs/assets/social-preview.png` + ≥2 张非徽章预览图/动图 + 含关键词的 `alt` |
| 6. 抗镜像裂图外链 | 5 | 5 | README 核心视觉图使用 `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/...` 绝对地址 |
| 7. 长尾问句式 FAQ | 10 | 8 | 独立 `## 常见问题（FAQ）` 章节，含 ≥3 个以问号结尾的真实用户检索问句 |
| 8. 双语检索索引 | 10 | 8 | 中文主文档附 `## English Overview`（或英文主文档附中文导览） |
| 9. 社区治理与隐私脱敏 | 8 | 8 | `.github/ISSUE_TEMPLATE/bug_report.yml`（含强制 API Key / 隐私脱敏复选框）+ `config.yml` |
| 10. 工程信任基建 | 7 | 7 | 根目录 `LICENSE` + GitHub Actions CI + 防泄漏与 SHA-256 校验发布脚本（`tools/release_guard.py`） |

## 20 个 Topics 矩阵分配建议

- **3–4 个品牌/拼音词**：仓库名、中文简称拼音、核心领域中文拼音（如 `zyntax`、`zenix`、`zamap`）。
- **5–6 个英文核心功能词**：准确描述产品能做什么（如 `music-player`、`ai-gateway`、`frontend-engineering`）。
- **4–5 个生态/运行平台词**：用户在哪运行或配合什么工具用（如 `codex`、`antigravity`、`windows`、`android`、`mcp-server`）。
- **4–5 个技术栈/价值词**：语言、框架、合规与架构特点（如 `golang`、`python`、`local-first`、`privacy`、`open-source`）。

## GitHub 平台限制与人工收尾项

1. **Description 上限 350 字符**，超长会被 API 拒绝。
2. **Topics 上限 20 个**，仅允许小写字母、数字与连字符（`^[a-z0-9][a-z0-9-]{0,48}[a-z0-9]$`）。
3. **Social Preview（Open Graph 封面图）** 无法通过 GitHub REST API 上传，需在仓库 **Settings → General → Social preview → Edit → Upload an image** 手动上传 `docs/assets/social-preview.png`（精确 `1280×640`）。
4. **隐私与安全**：`sync_github_about.ps1` 仅从环境变量 `$env:GITHUB_TOKEN` 读取令牌，绝不把 Token 写入任何脚本、配置文件或仓库提交。
