#!/usr/bin/env python3
"""Check theme-independent UI delivery conventions. Static evidence cannot establish rendered geometry."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys

EXTENSIONS = {".css", ".scss", ".less", ".html", ".htm", ".js", ".mjs", ".cjs",
              ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
SKIP = {".git", ".next", "node_modules", "dist", "build", "coverage", "__pycache__"}
TOKENS = ("ground", "surface", "primary", "text", "focus", "border")
VARIANTS = ("primary", "secondary", "ghost", "danger", "icon")
UNSAFE = re.compile(r"\b(?:innerHTML|outerHTML)\s*\+?=(?!=)|\bdangerouslySetInnerHTML\b|\bv-html\b")
ANCHOR = re.compile(r"""<(?:a|area|link)\b(?:[^>"'{}]|"[^"]*"|'[^']*'|\{[^{}]*\})*>""", re.I)
ATTR = re.compile(r"""([:\w.-]+)\s*=\s*\{?\s*(?:"([^"]*)"|'([^']*)'|([^\s}>]+))""")
COMMENTS = re.compile(
    r"""(?P<comment>/\*.*?\*/|<!--.*?-->|(?<!:)//[^\n]*)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`""",
    re.S,
)


def is_link(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def raise_error(error):
    raise error


def sources(target, tokens):
    if is_link(target) or not target.is_dir():
        raise ValueError(f"Expected a source directory, not a link: {target}")
    for base, dirs, files in os.walk(target, onerror=raise_error):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not is_link(Path(base, d)))
        for name in sorted(files):
            path = Path(base, name)
            if path.suffix.lower() in EXTENSIONS and not is_link(path) and path.is_file():
                yield path
    if tokens:
        if is_link(tokens) or not tokens.is_file():
            raise ValueError(f"Expected a token file, not a link: {tokens}")
        yield tokens


def surface_errors(path, source):
    for match in UNSAFE.finditer(source):
        yield f"{path}:{source.count(chr(10), 0, match.start()) + 1} {match.group()}"
    for tag in ANCHOR.finditer(source):
        attrs = {key.lower(): (a or b or c).lower() for key, a, b, c in ATTR.findall(tag.group())}
        if attrs.get("target") == "_blank":
            missing = {"noopener", "noreferrer"} - set(attrs.get("rel", "").split())
            if missing:
                line = source.count("\n", 0, tag.start()) + 1
                yield f"{path}:{line} _blank missing {' '.join(sorted(missing))}"


def check(target: Path, tokens: Path | None = None, single_view=False):
    checks = []
    errors = []
    chunks = []
    for path in sources(target, tokens):
        raw = path.read_text(encoding="utf-8-sig")
        source = COMMENTS.sub(lambda m: "\n" * m[0].count("\n") if m["comment"] else m[0], raw)
        if path.suffix.lower() not in {".css", ".scss", ".less"}:
            errors.extend(surface_errors(path, source))
        chunks.append(source)
    code = "\n".join(chunks)

    def record(name, missing):
        checks.append(dict(check_id=name, status="fail" if missing else "pass",
                           detail=", ".join(missing) if missing else "OK"))

    def require(name, rules):
        record(name, [f"missing {key}" for key, pattern in rules.items()
                      if not re.search(pattern, code)])

    focus = (r":focus-visible\b[^{}]*\{[^{}]*(?:outline(?:-color)?|box-shadow|border(?:-color)?|"
             r"background(?:-color)?|color)\s*:\s*(?!\s*(?:none|transparent|0)\s*[;}])[^\s;}]+")
    require("semantic-tokens", {
        **{f"--pf-{t}": rf"--pf-{t}\s*:\s*[^\s;}}]" for t in TOKENS},
        ":focus-visible": focus,
    })
    # Do not count token names or :not(:disabled) as variant/disabled definitions.
    states = re.sub(r":not\([^()]*\)", "", code)
    missing = []
    for variant in VARIANTS:
        pattern = rf"""(?:\.(?:(?:pf-)?(?:button|btn)--?)?{variant}(?![\w-])[^{{}};]*\{{|['"]{variant}['"]|(?<![\w-]){variant}\s*:)"""
        if variant == "icon":
            pattern += r"|\.(?:pf-)?icon-button\b[^{};]*\{"
        if not re.search(pattern, code):
            missing.append(f"missing {variant}")
    for state in ("hover", "active", "focus-visible", "disabled"):
        pattern = rf":{state}\b"
        if state == "disabled":
            pattern += r"""|\[aria-disabled\s*=\s*['"]?true['"]?\]"""
        if not re.search(rf"(?:{pattern})[^{{}};]*\{{", states):
            missing.append(f"missing :{state}")
    record("five-buttons", missing)

    if single_view:
        checks.append(dict(check_id="pixel-transition", status="na", detail="single view"))
    else:
        require("pixel-transition", {
            "grid mask": r"(?i)pf-route-mask|(?:pixel|grid)[-_]?(?:grid|mask|transition|overlay)\b",
            "inert": r"\binert\b",
            "reduced motion": r"prefers-reduced-motion\b",
            "cancellation": r"\bAbortController\b|\bclearTimeout\s*\(|AbortSignal\.timeout\(",
        })
    require("button-sound", {
        "tick": r"blog-button-tick|\b(?:webkit)?AudioContext\b",
        "mute guard": r"\b(?:soundEnabled|muted|data-no-sound)\b",
        "hover throttle": (
            r"(?i)(?:\b\w*(?:hover|throttle|cooldown)\w*[\w.]*\s*(?:[<>]=?|=|:)\s*[1-9]\d{1,2}\b"
            r"|[<>]=?\s*90\b"
            r"|throttle\([^)]*,\s*[1-9]\d{1,2}\b)"
        ),
        "visibility": r"document\s*\.\s*hidden\b|\bvisibilityState\b",
    })
    record("surface-hygiene", errors)
    return checks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--tokens", type=Path)
    parser.add_argument("--single-view", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        checks = check(args.target, args.tokens, args.single_view)
    except (OSError, ValueError) as exc:
        print(f"visual gate: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(checks, ensure_ascii=False, indent=2))
    else:
        for item in checks:
            print("{status} {check_id}: {detail}".format(**item))
    return int(any(item["status"] == "fail" for item in checks))


if __name__ == "__main__":
    raise SystemExit(main())
