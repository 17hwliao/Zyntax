#!/usr/bin/env python3
"""Single source of truth for repo-facade validation rules, regexes, and path safety."""

from __future__ import annotations

import re
import struct
from pathlib import Path, PureWindowsPath

PNG_SIG = b"\x89PNG\r\n\x1a\n"
STDLIB_PLACEHOLDER_MARKER = b"repo-facade-stdlib-placeholder"

TOPIC_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,48}[a-z0-9]$")
FAQ_HEADING_RE = re.compile(r"^##\s+.*(?:常见问题|FAQ)", re.M | re.I)
FAQ_QUESTION_RE = re.compile(r"^\*\*[^*\n]{6,}[？?]\*\*$|^###\s+[^\n]{6,}[？?]$", re.M)
ENGLISH_OVERVIEW_RE = re.compile(r"^##\s+English Overview", re.M | re.I)
CHINESE_OVERVIEW_RE = re.compile(r"^##\s+(?:中文简介|中文概览|Chinese Overview)", re.M | re.I)

BLACKHAT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Hidden CSS text", re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0\b", re.I)),
    ("Zero-size font stuffing", re.compile(r"font-size\s*:\s*0(?:px|pt|em|rem)?\b", re.I)),
    ("Keyword stuffing HTML comment", re.compile(r"<!--[^>]{180,}-->", re.S)),
]

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("API Key (sk-*)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub Classic PAT", re.compile(r"\bghp_[A-Za-z0-9]{30,}\b")),
    ("GitHub Fine-Grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]


def safe_repo_name(name: object) -> str:
    """Validate that a repository identifier is one safe directory segment."""
    if (
        not isinstance(name, str)
        or not name
        or name != name.strip()
        or name in (".", "..")
        or name.endswith(".")
        or re.search(r'[\\/\x00-\x1f<>:"|?*]', name)
        or PureWindowsPath(name).is_reserved()
    ):
        raise ValueError(f"Unsafe repository name for staging path: {name!r}")
    return name


def resolve_confined_child(root: Path, segment: str) -> Path:
    """Resolve root / segment and enforce strict containment inside root."""
    clean = safe_repo_name(segment)
    resolved_root = root.resolve()
    candidate = (resolved_root / clean).resolve()
    try:
        candidate.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError(f"Staging path escapes root: {candidate}") from exc
    if candidate == resolved_root:
        raise ValueError(f"Staging path must be a child of root: {candidate}")
    return candidate


def read_png_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != PNG_SIG or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def is_stdlib_placeholder_png(path: Path) -> bool:
    try:
        return STDLIB_PLACEHOLDER_MARKER in path.read_bytes()
    except OSError:
        return False
