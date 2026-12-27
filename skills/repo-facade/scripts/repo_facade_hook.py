#!/usr/bin/env python3
"""Natural-language auto-trigger router owned by skills/repo-facade.

Detects repo-upgrade / repo-facade / GitHub SEO prompts without requiring any
slash command, while honoring explicit negation and ignoring dependency upgrades.
"""

from __future__ import annotations

import re
from pathlib import Path

SKILL_FILE = Path.home() / ".codex" / "skills" / "repo-facade" / "SKILL.md"

EXPLICIT_REPO_FACADE = re.compile(
    r"(?:(?<![\w./\\-])\$repo-facade\b|"
    r"(?:使用|调用|加载|应用|启用|按照|走|use|load|apply|invoke)\s+(?:\$)?repo-facade\b)",
    re.IGNORECASE,
)

NEGATED_REPO_FACADE = re.compile(
    r"(?:不要(?:使用|调用|启用|走)?|无需|不用|不使用|不启用|禁止|别(?:再)?使用|"
    r"not\s+use|don't\s+use|do\s+not\s+use|without\s+using)\s*"
    r"(?:(?:\$)?repo-facade\b|仓库门面(?:链路)?|门面升级(?:链路)?)",
    re.IGNORECASE,
)

REPO_FACADE_TERMS = re.compile(
    r"(?:(?:我的)?(?:全部|所有|当前|这个|开源|github\s*)?仓库(?:的)?(?:门面)?升级|"
    r"升级(?:我的)?(?:全部|所有|当前|这个|开源|github\s*)?仓库|"
    r"(?:开源|github|项目|代码)?仓库(?:的)?(?:产品级)?(?:门面|包装|美化|体检|seo)|"
    r"(?:产品级|开源)?门面(?:升级|改造|体检|链路|优化)|"
    r"\b(?:github\s*seo|repo(?:sitory)?\s*(?:facade|upgrade|polish|seo)|social\s*preview)\b)",
    re.IGNORECASE,
)


def matches_prompt(prompt: str) -> bool:
    if not isinstance(prompt, str) or not prompt:
        return False
    if NEGATED_REPO_FACADE.search(prompt):
        return False
    return bool(EXPLICIT_REPO_FACADE.search(prompt) or REPO_FACADE_TERMS.search(prompt))


def build_context(skill_file: Path | None = None) -> str:
    target = skill_file or SKILL_FILE
    skill = str(target)
    checklist = str(target.parent / "references" / "facade-checklist.md")
    pipeline = str(target.parent / "scripts" / "run_pipeline.py")
    return (
        "【repo-facade 自动门面升级链路】"
        f"检测到仓库升级/门面需求，默认直接执行 `{skill}` 与 `{checklist}`（无需斜杠命令）。\n"
        f"执行步骤：1) 用 `audit_repo.py` 做 10 维度 100 分体检；2) 通过 `{pipeline}` 在本地 `staging/<repo>/` 生成 README（含 raw 外链、FAQ、English Overview）、1280×640 Social Preview、SVG 图标、脱敏 Issue 模板、防密钥泄漏 `release_guard.py` 与 `ABOUT_METADATA.json` 并过 `verify_facade.py` 门禁；"
        "3) `apply_staging.ps1` / `sync_github_about.ps1` 默认 Dry-Run，确认后再写入目标分支或远端。\n"
        "红线：严禁黑帽 SEO 隐藏文本、严禁泄漏密钥、未获授权严禁推送远端，且显式禁用 `personal-frontend` 个人漫画视觉覆盖。"
    )
