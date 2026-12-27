#!/usr/bin/env python3
"""Generate a complete, local-first product-grade GitHub repository facade staging bundle.

Outputs under --out-dir:
  - README.md
  - docs/assets/readme-mark.svg
  - docs/assets/social-preview.png
  - .github/ISSUE_TEMPLATE/bug_report.yml
  - .github/ISSUE_TEMPLATE/config.yml
  - tools/release_guard.py
  - ABOUT_METADATA.json
  - ABOUT_COPYPASTE.md
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from typing import Any

from facade_rules import safe_repo_name
from render_assets import render_social_preview, render_svg_mark


def raw_url(owner: str, repo: str, branch: str, repo_rel_path: str) -> str:
    clean = repo_rel_path.lstrip("/")
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{clean}"


def build_default_badges(profile: dict[str, Any]) -> list[dict[str, str]]:
    owner = profile["owner"]
    repo = profile["repo"]
    accent = profile.get("theme", {}).get("accent", "#18745a").lstrip("#")
    lic = profile.get("license", "Apache-2.0").replace("-", "--")
    ver = profile.get("version", "v1.0.0").replace("-", "--")
    return [
        {
            "alt": f"版本 {profile.get('version', 'v1.0.0')}",
            "src": f"https://img.shields.io/badge/version-{ver}-{accent}",
            "href": f"https://github.com/{owner}/{repo}/releases",
        },
        {
            "alt": "GitHub Stars",
            "src": f"https://img.shields.io/github/stars/{owner}/{repo}?color={accent}",
            "href": f"https://github.com/{owner}/{repo}/stargazers",
        },
        {
            "alt": f"License {profile.get('license', 'Apache-2.0')}",
            "src": f"https://img.shields.io/badge/license-{lic}-{accent}",
            "href": "LICENSE",
        },
        {
            "alt": "Issues",
            "src": f"https://img.shields.io/github/issues/{owner}/{repo}",
            "href": f"https://github.com/{owner}/{repo}/issues",
        },
    ]


def render_readme(profile: dict[str, Any]) -> str:
    owner = profile["owner"]
    repo = profile["repo"]
    branch = profile.get("default_branch", "main")
    mark_url = raw_url(owner, repo, branch, "docs/assets/readme-mark.svg")
    badges = profile.get("badges") or build_default_badges(profile)

    badge_lines: list[str] = []
    for b in badges:
        img = f'<img alt="{b["alt"]}" src="{b["src"]}" />'
        if b.get("href"):
            badge_lines.append(f'  <a href="{b["href"]}">{img}</a>')
        else:
            badge_lines.append(f"  {img}")

    cta_parts: list[str] = []
    for item in profile["cta_links"]:
        link = f'<a href="{item["href"]}">{item["label"]}</a>'
        cta_parts.append(f"<strong>{link}</strong>" if item.get("primary") else link)
    cta_block = "\n  · ".join(cta_parts)

    lines: list[str] = [
        '<p align="center">',
        f'  <img src="{mark_url}" width="88" height="88" alt="{profile["display_name"]}" />',
        "</p>",
        "",
        f'# {profile["h1_title"]}',
        "",
        '<p align="center">',
        *badge_lines,
        "</p>",
        "",
        profile["lead_summary"].strip(),
        "",
        '<p align="center">',
        f"  {cta_block}",
        "</p>",
        "",
    ]

    if profile.get("boundary_notice"):
        lines.append(f"> {profile['boundary_notice'].strip()}")
        lines.append("")

    # Visual gallery section (uses raw.githubusercontent.com so mirrors never break)
    gallery = profile.get("visual_gallery") or []
    social_url = raw_url(owner, repo, branch, "docs/assets/social-preview.png")
    lines.append("### 界面与视觉预览")
    lines.append("")
    if gallery:
        if len(gallery) == 1:
            g = gallery[0]
            g_url = raw_url(owner, repo, branch, g["repo_path"])
            lines.extend([
                '<p align="center">',
                f'  <img src="{g_url}" width="820" alt="{g["alt"]}" />',
                "</p>",
                "",
            ])
        else:
            lines.append("<table>")
            for idx in range(0, len(gallery), 2):
                row = gallery[idx : idx + 2]
                lines.append("  <tr>")
                for g in row:
                    g_url = raw_url(owner, repo, branch, g["repo_path"])
                    lines.append(
                        f'    <td valign="top" width="50%">'
                        f'<img src="{g_url}" width="400" alt="{g["alt"]}" /><br />'
                        f'<sub>{g["caption"]}</sub></td>'
                    )
                lines.append("  </tr>")
            lines.append("</table>")
            lines.append("")
    else:
        lines.extend([
            '<p align="center">',
            f'  <img src="{social_url}" width="820" alt="{profile["display_name"]} 产品概览：{profile["tagline"]}" />',
            "</p>",
            "",
        ])

    # Highlights table
    lines.extend([
        '<a id="highlights"></a>',
        "",
        "## 核心亮点",
        "",
        "| 使用场景 | 提供的能力与设计 |",
        "| :--- | :--- |",
    ])
    for row in profile["highlights"]:
        lines.append(f'| {row["scenario"]} | {row["capability"]} |')
    lines.append("")

    # Quick start
    qs = profile["quick_start"]
    shell = qs.get("shell", "bash")
    lines.extend([
        '<a id="start"></a>',
        "",
        "## 快速上手",
        "",
        qs["intro"].strip(),
        "",
        f"```{shell}",
        *qs["commands"],
        "```",
        "",
    ])

    # Security / Engineering boundaries
    sec_rows = profile.get("security_boundaries") or []
    if sec_rows:
        lines.extend([
            '<a id="boundaries"></a>',
            "",
            "## 工程边界与可核验保证",
            "",
            "| 环节 | 可核对的证据 | 异常与安全兜底 |",
            "| :--- | :--- | :--- |",
        ])
        for row in sec_rows:
            lines.append(f'| {row["stage"]} | {row["evidence"]} | {row["fallback"]} |')
        lines.append("")

    # FAQ (long-tail natural questions)
    lines.extend([
        '<a id="faq"></a>',
        "",
        "## 常见问题（FAQ）",
        "",
    ])
    for item in profile["faq"]:
        q = item["question"].strip()
        if not q.endswith(("？", "?")):
            q += "？"
        lines.append(f"**{q}**")
        lines.append("")
        lines.append(item["answer"].strip())
        lines.append("")

    # English Overview
    lines.extend([
        '<a id="english"></a>',
        "",
        "## English Overview",
        "",
        profile["english_overview"].strip(),
        "",
        "## 许可",
        "",
        f'本项目以 **{profile.get("license", "Apache-2.0")}** 开源发布，详见 [LICENSE](LICENSE)。',
        "",
    ])

    return "\n".join(lines)


def render_issue_templates(profile: dict[str, Any]) -> tuple[str, str]:
    owner = profile["owner"]
    repo = profile["repo"]
    it = profile.get("issue_template", {})
    comp_label = it.get("component_label", "涉及模块 / 使用场景")
    comp_options = it.get("component_options") or ["安装与环境配置", "核心功能与交互", "文档与示例", "其他"]
    env_placeholder = it.get("env_placeholder", "例如：Windows 11 / macOS 15 / Python 3.11 / Node 22")
    docs_url = it.get("docs_url") or f"https://github.com/{owner}/{repo}#start"
    docs_about = it.get("docs_about") or "查看安装步骤、配置说明与常见问题排查"

    options_yaml = "\n".join(f"        - {opt}" for opt in comp_options)
    bug_yml = f"""name: 问题反馈（Bug Report）
description: 反馈运行异常、边界缺陷或文档不一致（提交前请先脱敏）
title: "[Bug]: "
labels: ["bug"]
body:
  - type: markdown
    attributes:
      value: |
        感谢反馈！提交前请先查阅 [使用说明与常见问题]({docs_url})。
        **严禁公开 API Key、Token、Cookie、账号密码或未脱敏的个人隐私日志。**

  - type: input
    id: version
    attributes:
      label: 版本号 / Commit
      placeholder: "例如：{profile.get('version', 'v1.0.0')} 或最新 main 分支 commit"
    validations:
      required: true

  - type: dropdown
    id: component
    attributes:
      label: {comp_label}
      options:
{options_yaml}
    validations:
      required: true

  - type: input
    id: env
    attributes:
      label: 运行环境
      placeholder: "{env_placeholder}"
    validations:
      required: true

  - type: textarea
    id: repro
    attributes:
      label: 问题描述与最小复现步骤
      placeholder: |
        1. 执行操作 / 命令 ...
        2. 预期结果 ...
        3. 实际现象与脱敏报错信息 ...
    validations:
      required: true

  - type: checkboxes
    id: privacy
    attributes:
      label: 隐私与安全确认（必选）
      options:
        - label: 我已确认提交内容及附件已脱敏，不包含任何 API Key、Token、Cookie、密码或个人敏感路径
          required: true
        - label: 我已确认在最新稳定版或最新 main 分支复现该问题
          required: true
"""

    config_yml = f"""blank_issues_enabled: true
contact_links:
  - name: 文档与常见问题（FAQ）
    url: {docs_url}
    about: {docs_about}
  - name: 获取最新稳定版本
    url: https://github.com/{owner}/{repo}/releases/latest
    about: 查看版本变更说明与 SHA-256 校验文件
"""
    return bug_yml, config_yml


def render_about_files(profile: dict[str, Any]) -> tuple[str, str]:
    about = {
        "owner": profile["owner"],
        "repo": profile["repo"],
        "description": profile["description"],
        "homepage": profile.get("homepage", ""),
        "topics": profile["topics"],
        "social_preview_path": "docs/assets/social-preview.png",
    }
    about_json = json.dumps(about, ensure_ascii=False, indent=2) + "\n"

    topics_space = " ".join(profile["topics"])
    about_md = f"""# GitHub About 元数据清单 · `{profile['owner']}/{profile['repo']}`

> 可直接使用 `scripts/sync_github_about.ps1 -Metadata ABOUT_METADATA.json -DryRun` 预演并同步，或按下方内容手动填入 GitHub 仓库右侧 **About → Settings**。

## 1. Description（{len(profile['description'])}/350 字符）

```text
{profile['description']}
```

## 2. Website / Homepage

```text
{profile.get('homepage') or '(留空或指向 releases/latest)'}
```

## 3. Topics（{len(profile['topics'])}/20 个白帽关键词）

```text
{topics_space}
```

## 4. Social Preview（1280×640 封面图）

GitHub REST API 暂未开放 Social Preview 上传接口，请在仓库 **Settings → General → Social preview → Edit → Upload an image** 中上传：

- `docs/assets/social-preview.png`
"""
    return about_json, about_md


def render_faq_block(profile: dict[str, Any]) -> str:
    lines = [
        "<!-- repo-facade:faq:start -->",
        '<a id="faq"></a>',
        "",
        "## 常见问题（FAQ）",
        "",
    ]
    for item in profile["faq"]:
        q = item["question"].strip()
        if not q.endswith(("？", "?")):
            q += "？"
        lines.append(f"**{q}**")
        lines.append("")
        lines.append(item["answer"].strip())
        lines.append("")
    lines.append("<!-- repo-facade:faq:end -->")
    return "\n".join(lines)


def render_english_block(profile: dict[str, Any]) -> str:
    return "\n".join([
        "<!-- repo-facade:english:start -->",
        '<a id="english"></a>',
        "",
        "## English Overview",
        "",
        profile["english_overview"].strip(),
        "<!-- repo-facade:english:end -->",
    ])


def merge_readme_slots(existing_readme: str, profile: dict[str, Any]) -> str:
    """Non-destructively insert or refresh marked FAQ & English Overview blocks."""
    result = existing_readme.rstrip()
    for slot_name, block in (
        ("faq", render_faq_block(profile)),
        ("english", render_english_block(profile)),
    ):
        pattern = re.compile(
            rf"<!--\s*repo-facade:{slot_name}:start\s*-->.*?<!--\s*repo-facade:{slot_name}:end\s*-->",
            re.S,
        )
        if pattern.search(result):
            result = pattern.sub(lambda _: block, result, count=1)
        else:
            result = result + "\n\n" + block
    return result + "\n"


def generate_staging_bundle(
    profile_path: Path,
    out_dir: Path,
    template_root: Path,
    *,
    merge_readme_path: Path | None = None,
) -> None:
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    safe_repo_name(profile.get("repo"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Visual assets
    assets_dir = out_dir / "docs" / "assets"
    render_svg_mark(profile, assets_dir / "readme-mark.svg")
    render_social_preview(profile, assets_dir / "social-preview.png")

    # 2. README.md (full render or slot-based merge against an existing README)
    if merge_readme_path is not None and merge_readme_path.is_file():
        existing = merge_readme_path.read_text(encoding="utf-8-sig")
        readme_text = merge_readme_slots(existing, profile)
    else:
        readme_text = render_readme(profile)
    (out_dir / "README.md").write_text(readme_text, encoding="utf-8", newline="\n")

    # 3. Issue templates
    issue_dir = out_dir / ".github" / "ISSUE_TEMPLATE"
    issue_dir.mkdir(parents=True, exist_ok=True)
    bug_yml, cfg_yml = render_issue_templates(profile)
    (issue_dir / "bug_report.yml").write_text(bug_yml, encoding="utf-8", newline="\n")
    (issue_dir / "config.yml").write_text(cfg_yml, encoding="utf-8", newline="\n")

    # 4. Reusable leak-scanning release packager
    tools_dir = out_dir / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(template_root / "release_guard.py", tools_dir / "release_guard.py")

    # 5. About metadata & human copy-paste sheet
    about_json, about_md = render_about_files(profile)
    (out_dir / "ABOUT_METADATA.json").write_text(about_json, encoding="utf-8", newline="\n")
    (out_dir / "ABOUT_COPYPASTE.md").write_text(about_md, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate local staging facade bundle from a repo profile.")
    parser.add_argument("--profile", required=True, help="Path to repo facade profile JSON.")
    parser.add_argument("--out-dir", required=True, help="Output staging directory.")
    parser.add_argument(
        "--merge-readme",
        help="Optional existing README.md path to preserve body content and only merge FAQ/English slots.",
    )
    args = parser.parse_args()

    script_root = Path(__file__).resolve().parents[1]
    generate_staging_bundle(
        Path(args.profile),
        Path(args.out_dir),
        script_root / "templates",
        merge_readme_path=Path(args.merge_readme) if args.merge_readme else None,
    )
    print(f"OK: Generated complete staging facade bundle -> {Path(args.out_dir).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
