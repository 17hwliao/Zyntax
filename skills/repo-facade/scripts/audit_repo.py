#!/usr/bin/env python3
"""10-dimension, 100-point GitHub Repository Facade & White-Hat SEO Auditor.

Supports two modes:
1. Snapshot mode (--snapshot repos.json): audits all repositories in a GitHub API JSON list.
2. Local repo mode (--repo-dir path --meta about.json): performs deep inspection of README,
   visual assets, Issue Templates, CI workflows, LICENSE, and release guard scripts.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

TOPIC_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,48}[a-z0-9]$")


@dataclass
class DimensionScore:
    key: str
    label: str
    score: int
    max_score: int
    notes: str


@dataclass
class RepoAuditResult:
    full_name: str
    repo: str
    stars: int
    language: str
    default_branch: str
    mode: str
    total_score: int
    max_score: int
    grade: str
    dimensions: list[DimensionScore]
    missing_actions: list[str]


def compute_grade(score: int, max_score: int) -> str:
    pct = (score / max_score * 100) if max_score else 0
    if pct >= 90:
        return "S (标杆级)"
    if pct >= 75:
        return "A (良好)"
    if pct >= 55:
        return "B (待补齐)"
    return "C (急需改造)"


def score_description(desc: str | None) -> tuple[DimensionScore, list[str]]:
    text = (desc or "").strip()
    actions: list[str] = []
    if not text:
        return DimensionScore("description", "About 简介关键词密度", 0, 10, "缺失仓库 Description"), [
            "补齐 60–220 字符的高意图 Description（核心品类词前置 + 3–4 个核心卖点）"
        ]
    length = len(text)
    has_separator = any(ch in text for ch in ("｜", "|", "·", "：", ":", "—"))
    if 45 <= length <= 260 and has_separator:
        return DimensionScore("description", "About 简介关键词密度", 10, 10, f"长度 {length} 字符，结构清晰"), []
    if 25 <= length <= 320:
        actions.append("优化 Description：前置搜索意图关键词并补充具体特性卖点（建议 60–200 字符）")
        return DimensionScore("description", "About 简介关键词密度", 7, 10, f"长度 {length} 字符，可增强卖点密度"), actions
    actions.append("重写过短或过长的 Description，避免泛泛描述")
    return DimensionScore("description", "About 简介关键词密度", 3, 10, f"长度 {length} 字符（偏短或偏长）"), actions


def score_topics(topics: list[str] | None) -> tuple[DimensionScore, list[str]]:
    items = [t.strip() for t in (topics or []) if t and t.strip()]
    count = len(items)
    valid = [t for t in items if TOPIC_SLUG_RE.match(t)]
    actions: list[str] = []
    if count >= 16 and len(valid) == count and count <= 20:
        return DimensionScore("topics", "GitHub Topics 关键词矩阵", 15, 15, f"{count}/20 个合规标签（已接近或拉满上限）"), []
    if count >= 10:
        actions.append(f"将 Topics 从 {count} 个扩充至 16–20 个（补齐拼音/同义词/生态词/场景词）")
        return DimensionScore("topics", "GitHub Topics 关键词矩阵", 10, 15, f"{count}/20 个标签，仍有扩充空间"), actions
    if count >= 4:
        actions.append(f"Topics 仅 {count} 个，建议按「品牌/拼音 + 英文功能 + 生态运行时 + 热词」补满 16–20 个")
        return DimensionScore("topics", "GitHub Topics 关键词矩阵", 6, 15, f"仅 {count}/20 个标签，搜索覆盖偏窄"), actions
    actions.append("配置 16–20 个白帽 GitHub Topics 关键词矩阵")
    return DimensionScore("topics", "GitHub Topics 关键词矩阵", 0, 15, f"仅 {count} 个标签"), actions


def score_homepage(homepage: str | None) -> tuple[DimensionScore, list[str]]:
    url = (homepage or "").strip()
    if url.startswith(("https://", "http://")):
        return DimensionScore("homepage", "Homepage / Release 直链", 5, 5, f"已配置：{url}"), []
    return DimensionScore("homepage", "Homepage / Release 直链", 0, 5, "未配置 Homepage"), [
        "配置 Homepage 指向 Releases 最新版、文档站或演示地址"
    ]


def audit_snapshot_item(item: dict[str, Any]) -> RepoAuditResult:
    """Audit using GitHub repository metadata snapshot (30-point metadata slice normalized to 100%)."""
    dims: list[DimensionScore] = []
    actions: list[str] = []

    d_desc, a_desc = score_description(item.get("description"))
    d_topics, a_topics = score_topics(item.get("topics"))
    d_home, a_home = score_homepage(item.get("homepage"))
    dims.extend([d_desc, d_topics, d_home])
    actions.extend(a_desc + a_topics + a_home)

    # License check (5 pts in metadata mode)
    lic = (item.get("license") or {}).get("spdx_id")
    if lic and lic != "NOASSERTION":
        dims.append(DimensionScore("license", "开源许可证", 5, 5, f"{lic}"))
    else:
        dims.append(DimensionScore("license", "开源许可证", 0, 5, "未检测到标准 LICENSE"))
        actions.append("补充标准开源协议（如 Apache-2.0 / MIT）")

    total = sum(d.score for d in dims)
    max_score = sum(d.max_score for d in dims)
    return RepoAuditResult(
        full_name=item.get("full_name", item.get("name", "unknown")),
        repo=item.get("name", "unknown"),
        stars=int(item.get("stargazers_count", 0)),
        language=item.get("language") or "—",
        default_branch=item.get("default_branch") or "main",
        mode="metadata-snapshot",
        total_score=total,
        max_score=max_score,
        grade=compute_grade(total, max_score),
        dimensions=dims,
        missing_actions=actions,
    )


def audit_local_repo(repo_dir: Path, meta: dict[str, Any]) -> RepoAuditResult:
    """Full 10-dimension, 100-point deep audit on a local repository or staging bundle."""
    dims: list[DimensionScore] = []
    actions: list[str] = []

    d_desc, a_desc = score_description(meta.get("description"))
    d_topics, a_topics = score_topics(meta.get("topics"))
    d_home, a_home = score_homepage(meta.get("homepage"))
    dims.extend([d_desc, d_topics, d_home])
    actions.extend(a_desc + a_topics + a_home)

    readme_path = repo_dir / "README.md"
    readme = readme_path.read_text(encoding="utf-8", errors="ignore") if readme_path.exists() else ""

    # 4. README hero & conversion (15 pts)
    hero_score = 0
    hero_notes: list[str] = []
    if re.search(r"<img\b[^>]*alt=[\"'][^\"']+[\"']|!\[[^\]]+\]", readme[:2500]):
        hero_score += 4
        hero_notes.append("首屏含视觉标识")
    else:
        actions.append("README 顶部补充项目 SVG Logo 或视觉横幅")
    if re.search(r"(^#\s+.+|<h1\b[^>]*>.+</h1>)", readme[:2500], re.M):
        hero_score += 3
        hero_notes.append("H1 清晰")
    badge_count = len(re.findall(r"img\.shields\.io|badge\.svg", readme))
    if badge_count >= 3:
        hero_score += 4
        hero_notes.append(f"{badge_count} 个徽章")
    else:
        actions.append("补齐 ≥3 个 Shields.io 信任徽章（版本/CI/License/Stars 等）")
    if re.search(r"(#faq|#english|#quick-start|#快速|#安装|releases/latest)", readme[:3500], re.I):
        hero_score += 4
        hero_notes.append("含首屏快捷导航/CTA")
    else:
        actions.append("首屏补充核心 CTA 直链（安装/快速上手/FAQ/English）")
    dims.append(DimensionScore("hero", "README 首屏转化区", hero_score, 15, "；".join(hero_notes) or "缺少首屏结构"))

    # 5. Visual assets & alt text (15 pts)
    visual_score = 0
    visual_notes: list[str] = []
    social_candidates = [
        repo_dir / "docs" / "assets" / "social-preview.png",
        repo_dir / "assets" / "social-preview.png",
    ]
    social_found = next((p for p in social_candidates if p.exists()), None)
    if social_found:
        visual_score += 8
        visual_notes.append(f"含封面图 {social_found.relative_to(repo_dir).as_posix()}")
    else:
        actions.append("生成 1280×640 docs/assets/social-preview.png 并在 GitHub Settings 上传")
    img_tags = re.findall(r"<img\b[^>]*>|!\[[^\]]*\]\([^)]+\)", readme)
    non_badge_imgs = [t for t in img_tags if "img.shields.io" not in t and "badge.svg" not in t]
    if len(non_badge_imgs) >= 2:
        visual_score += 4
        visual_notes.append(f"{len(non_badge_imgs)} 处非徽章视觉图")
    else:
        actions.append("补充至少 1–2 张界面预览图或实机操作 GIF")
    has_rich_alt = any(
        (m := re.search(r'alt="([^"]+)"|!\[([^\]]+)\]', t)) and len((m.group(1) or m.group(2) or "").strip()) >= 8
        for t in non_badge_imgs
    )
    if has_rich_alt:
        visual_score += 3
        visual_notes.append("alt 文本语义完整")
    else:
        actions.append("为所有预览图补充含核心场景关键词的语义化 alt 文本")
    dims.append(DimensionScore("visuals", "视觉资产与 alt 语义", visual_score, 15, "；".join(visual_notes) or "缺少视觉预览"))

    # 6. Raw GitHub URLs (5 pts)
    if "raw.githubusercontent.com/" in readme:
        dims.append(DimensionScore("raw_urls", "抗镜像裂图外链", 5, 5, "已使用 raw.githubusercontent.com 绝对外链"))
    else:
        dims.append(DimensionScore("raw_urls", "抗镜像裂图外链", 0, 5, "未使用 raw.githubusercontent.com 绝对图片链接"))
        actions.append("将 README 主视觉图片改为 raw.githubusercontent.com 绝对地址，避免镜像站裂图")

    # 7. FAQ long-tail queries (10 pts)
    faq_heading = re.search(r"^##\s+.*(?:常见问题|FAQ)", readme, re.M | re.I)
    faq_questions = re.findall(r"^\*\*[^*\n]{6,}[？?]\*\*$|^###\s+[^\n]{6,}[？?]$", readme, re.M)
    if faq_heading and len(faq_questions) >= 3:
        dims.append(DimensionScore("faq", "长尾问句式 FAQ", 10, 10, f"包含 {len(faq_questions)} 个自然问句"))
    elif faq_heading:
        dims.append(DimensionScore("faq", "长尾问句式 FAQ", 5, 10, f"有 FAQ 章节，但仅 {len(faq_questions)} 个问句"))
        actions.append("在 FAQ 中补充至 ≥3 个带问号的自然长尾检索问题")
    else:
        dims.append(DimensionScore("faq", "长尾问句式 FAQ", 0, 10, "缺失 FAQ 章节"))
        actions.append("新增「## 常见问题（FAQ）」章节，覆盖 3–5 个真实高频搜索问句")

    # 8. Bilingual index (10 pts)
    has_zh = bool(re.search(r"[\u4e00-\u9fff]{10,}", readme))
    has_en_overview = bool(re.search(r"^##\s+English Overview", readme, re.M | re.I))
    has_zh_overview = bool(re.search(r"^##\s+(?:中文简介|中文概览|Chinese Overview)", readme, re.M | re.I))
    if has_zh and has_en_overview:
        dims.append(DimensionScore("bilingual", "双语检索索引", 10, 10, "中文主文档 + English Overview"))
    elif has_zh_overview:
        dims.append(DimensionScore("bilingual", "双语检索索引", 10, 10, "英文主文档 + 中文导览"))
    else:
        dims.append(DimensionScore("bilingual", "双语检索索引", 0, 10, "仅单一语言索引"))
        actions.append("在 README 末尾补充「## English Overview」（或中文导览）以覆盖双语搜索")

    # 9. Community governance & privacy-checked Issue Template (8 pts)
    bug_yml = repo_dir / ".github" / "ISSUE_TEMPLATE" / "bug_report.yml"
    cfg_yml = repo_dir / ".github" / "ISSUE_TEMPLATE" / "config.yml"
    gov_score = 0
    gov_notes: list[str] = []
    if bug_yml.exists():
        content = bug_yml.read_text(encoding="utf-8", errors="ignore")
        gov_score += 5 if ("checkboxes" in content and ("脱敏" in content or "API Key" in content)) else 3
        gov_notes.append("含 bug_report.yml")
    else:
        actions.append("新增 .github/ISSUE_TEMPLATE/bug_report.yml（带强制隐私/Key 脱敏勾选）")
    if cfg_yml.exists():
        gov_score += 3
        gov_notes.append("含 config.yml 导流")
    else:
        actions.append("新增 .github/ISSUE_TEMPLATE/config.yml 引导至文档与最新 Release")
    dims.append(DimensionScore("governance", "Issue 表单与隐私脱敏", gov_score, 8, "；".join(gov_notes) or "缺失 Issue 模板"))

    # 10. Engineering trust infrastructure (7 pts)
    infra_score = 0
    infra_notes: list[str] = []
    if (repo_dir / "LICENSE").exists() or meta.get("license"):
        infra_score += 2
        infra_notes.append("LICENSE")
    else:
        actions.append("补充根目录 LICENSE 文件")
    workflows_dir = repo_dir / ".github" / "workflows"
    if workflows_dir.exists() and any(workflows_dir.glob("*.yml")):
        infra_score += 2
        infra_notes.append("GitHub Actions CI")
    else:
        actions.append("补充最小 CI workflow（语法检查 / 单元测试）")
    release_tools = [
        repo_dir / "tools" / "release_guard.py",
        repo_dir / "tools" / "package_release.py",
        repo_dir / "scripts" / "release_guard.py",
    ]
    if any(p.exists() for p in release_tools):
        infra_score += 3
        infra_notes.append("防泄漏/SHA256 发布脚本")
    else:
        actions.append("引入 tools/release_guard.py 实现防 Key 泄漏扫描与 SHA256SUMS 打包")
    dims.append(DimensionScore("infra", "工程信任基建", infra_score, 7, "、".join(infra_notes) or "缺少工程基建"))

    total = sum(d.score for d in dims)
    max_score = sum(d.max_score for d in dims)
    return RepoAuditResult(
        full_name=f"{meta.get('owner', 'owner')}/{meta.get('repo', repo_dir.name)}",
        repo=meta.get("repo", repo_dir.name),
        stars=int(meta.get("stars", 0)),
        language=meta.get("language", "—"),
        default_branch=meta.get("default_branch", "main"),
        mode="full-100pt",
        total_score=total,
        max_score=max_score,
        grade=compute_grade(total, max_score),
        dimensions=dims,
        missing_actions=actions,
    )


def render_markdown_report(results: list[RepoAuditResult], title: str) -> str:
    lines = [
        f"# {title}",
        "",
        f"> 共体检 **{len(results)}** 个仓库，按得分从高到低排序。",
        "",
        "| 仓库 | 语言 | Stars | 模式 | 得分 | 等级 | 核心待补项 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in sorted(results, key=lambda x: (-x.total_score / max(x.max_score, 1), -x.stars, x.repo.lower())):
        top_gaps = "；".join(r.missing_actions[:2]) if r.missing_actions else "已达标杆标准"
        lines.append(
            f"| `{r.full_name}` | {r.language} | {r.stars} | `{r.mode}` | **{r.total_score}/{r.max_score}** | {r.grade} | {top_gaps} |"
        )
    lines.append("")
    lines.append("## 逐仓明细")
    lines.append("")
    for r in sorted(results, key=lambda x: (-x.total_score / max(x.max_score, 1), -x.stars)):
        lines.append(f"### `{r.full_name}`（{r.total_score}/{r.max_score} · {r.grade}）")
        lines.append("")
        lines.append("| 维度 | 得分 | 说明 |")
        lines.append("| :--- | :---: | :--- |")
        for d in r.dimensions:
            lines.append(f"| {d.label} | {d.score}/{d.max_score} | {d.notes} |")
        if r.missing_actions:
            lines.append("")
            lines.append("**建议动作：**")
            for act in r.missing_actions:
                lines.append(f"- {act}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit GitHub repository facades and SEO health.")
    parser.add_argument("--snapshot", help="Path to GitHub search_repositories JSON snapshot.")
    parser.add_argument("--repo-dir", help="Local repository or staging directory for full 100-pt audit.")
    parser.add_argument("--meta", help="Profile/About JSON file paired with --repo-dir.")
    parser.add_argument("--out-md", help="Write Markdown audit report to this path.")
    parser.add_argument("--out-json", help="Write structured JSON audit results to this path.")
    args = parser.parse_args()

    results: list[RepoAuditResult] = []
    title = "GitHub 仓库产品级门面体检报告"

    if args.snapshot:
        raw = json.loads(Path(args.snapshot).read_text(encoding="utf-8-sig"))
        items = raw.get("items", raw if isinstance(raw, list) else [])
        results.extend(audit_snapshot_item(item) for item in items)
        title = "GitHub 账号全仓门面元数据体检报告（对齐 zhihuishu 标杆）"

    if args.repo_dir:
        meta = json.loads(Path(args.meta).read_text(encoding="utf-8-sig")) if args.meta else {}
        results.append(audit_local_repo(Path(args.repo_dir).resolve(), meta))
        if not args.snapshot:
            title = f"{results[-1].full_name} 深度门面体检报告（100 分制）"

    if not results:
        parser.error("Provide --snapshot and/or --repo-dir.")

    md = render_markdown_report(results, title)
    if args.out_md:
        out_md = Path(args.out_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md, encoding="utf-8", newline="\n")
    else:
        print(md)

    if args.out_json:
        out_json = Path(args.out_json)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(
            json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
