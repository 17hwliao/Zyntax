#!/usr/bin/env python3
"""Zero-dependency quality, white-hat SEO, PNG dimension, and secret-leak gatekeeper."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from facade_rules import (
    BLACKHAT_PATTERNS,
    ENGLISH_OVERVIEW_RE,
    FAQ_HEADING_RE,
    FAQ_QUESTION_RE,
    SECRET_PATTERNS,
    TOPIC_SLUG_RE,
    is_stdlib_placeholder_png,
    read_png_size,
)


def verify_staging(staging_dir: Path, profile_path: Path | None = None) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    required_files = [
        "README.md",
        "docs/assets/readme-mark.svg",
        "docs/assets/social-preview.png",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/config.yml",
        "tools/release_guard.py",
        "ABOUT_METADATA.json",
        "ABOUT_COPYPASTE.md",
    ]
    for rel in required_files:
        if not (staging_dir / rel).exists():
            errors.append(f"Missing required staging artifact: {rel}")

    about_path = staging_dir / "ABOUT_METADATA.json"
    if about_path.exists():
        about = json.loads(about_path.read_text(encoding="utf-8-sig"))
        desc = (about.get("description") or "").strip()
        if not desc:
            errors.append("ABOUT_METADATA.json: description is empty.")
        elif len(desc) > 350:
            errors.append(f"ABOUT_METADATA.json: description exceeds GitHub 350-char limit ({len(desc)}).")
        topics = about.get("topics") or []
        if len(topics) > 20:
            errors.append(f"ABOUT_METADATA.json: topics exceed GitHub 20-tag limit ({len(topics)}).")
        if len(topics) < 12:
            warnings.append(f"ABOUT_METADATA.json: only {len(topics)} topics (recommended 16-20).")
        if len(set(topics)) != len(topics):
            errors.append("ABOUT_METADATA.json: duplicate topics detected.")
        for t in topics:
            if not TOPIC_SLUG_RE.match(t):
                errors.append(f"Invalid GitHub topic slug: '{t}'")

    png_path = staging_dir / "docs" / "assets" / "social-preview.png"
    if png_path.exists():
        size = read_png_size(png_path)
        if size is None:
            errors.append("social-preview.png is not a valid PNG file.")
        elif size != (1280, 640):
            errors.append(f"social-preview.png must be 1280x640, got {size[0]}x{size[1]}.")
        elif is_stdlib_placeholder_png(png_path):
            warnings.append(
                "social-preview.png uses the stdlib placeholder backend (no text typography); "
                "install Pillow and re-render before uploading to GitHub Social Preview."
            )

    svg_path = staging_dir / "docs" / "assets" / "readme-mark.svg"
    if svg_path.exists():
        svg_text = svg_path.read_text(encoding="utf-8-sig", errors="ignore")
        if "<svg" not in svg_text or "</svg>" not in svg_text:
            errors.append("docs/assets/readme-mark.svg is not a valid SVG document.")

    readme_path = staging_dir / "README.md"
    if readme_path.exists():
        readme = readme_path.read_text(encoding="utf-8-sig")
        for label, pat in BLACKHAT_PATTERNS:
            if pat.search(readme):
                errors.append(f"White-hat SEO violation in README.md: {label}")
        if "raw.githubusercontent.com/" not in readme:
            errors.append("README.md: missing raw.githubusercontent.com absolute image URLs.")
        if not FAQ_HEADING_RE.search(readme):
            errors.append("README.md: missing '## 常见问题（FAQ）' section.")
        if not ENGLISH_OVERVIEW_RE.search(readme):
            errors.append("README.md: missing '## English Overview' section.")
        faq_qs = FAQ_QUESTION_RE.findall(readme)
        if len(faq_qs) < 3:
            errors.append(f"README.md: FAQ requires >=3 natural question headings, found {len(faq_qs)}.")
        for m in re.finditer(r"<img\b[^>]*>", readme):
            tag = m.group(0)
            alt_m = re.search(r'alt="([^"]+)"', tag)
            if not alt_m or not alt_m.group(1).strip():
                errors.append(f"README.md: <img> missing non-empty alt attribute: {tag[:80]}")

    bug_path = staging_dir / ".github" / "ISSUE_TEMPLATE" / "bug_report.yml"
    if bug_path.exists():
        bug_text = bug_path.read_text(encoding="utf-8-sig")
        if "checkboxes" not in bug_text or "API Key" not in bug_text:
            errors.append("bug_report.yml: missing mandatory API Key / privacy sanitization checkbox.")

    for file_path in sorted(staging_dir.rglob("*")):
        if not file_path.is_file() or file_path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
            continue
        if file_path.name == "release_guard.py":
            continue
        text = file_path.read_text(encoding="utf-8-sig", errors="ignore")
        rel = file_path.relative_to(staging_dir).as_posix()
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"Secret leak detected in {rel}: {label}")

    if profile_path and profile_path.exists() and about_path.exists():
        prof = json.loads(profile_path.read_text(encoding="utf-8-sig"))
        about = json.loads(about_path.read_text(encoding="utf-8-sig"))
        if prof.get("description") != about.get("description"):
            errors.append("ABOUT_METADATA.json description drifted from profile.")
        if prof.get("topics") != about.get("topics"):
            errors.append("ABOUT_METADATA.json topics drifted from profile.")

    return (len(errors) == 0), errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify staged product-grade repo facade bundle.")
    parser.add_argument("--staging", required=True, help="Staging directory to validate.")
    parser.add_argument("--profile", help="Optional source profile JSON for drift check.")
    args = parser.parse_args()

    ok, errors, warnings = verify_staging(
        Path(args.staging).resolve(),
        Path(args.profile).resolve() if args.profile else None,
    )
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}", file=sys.stderr)
    if not ok:
        return 1
    print(f"PASS: All facade, white-hat SEO, visual, and security gates passed for {args.staging}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
