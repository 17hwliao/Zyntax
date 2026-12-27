#!/usr/bin/env python3
"""Unified UserPromptSubmit hook for Zyntax slash-command scene injection."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import time

DEFAULT_HOST_ROOT = Path.home() / ".codex"
ARM_TTL_SECONDS = 12 * 60 * 60

SLASH_COMMAND_RE = re.compile(
    r"(?<![\w./\\:-])/(fe-[a-z0-9]+(?:-[a-z0-9]+)*)(?![\w-])",
    re.IGNORECASE,
)
NEGATED_COMMAND_PREFIX = re.compile(
    r"(?:不要(?:使用|调用|启用)?|无需|不用|不使用|不启用|禁止|别(?:再)?使用|"
    r"not\s+use|don't\s+use|do\s+not\s+use|without\s+using)\s*$",
    re.IGNORECASE,
)
NEGATED_PERSONAL_VISUAL = re.compile(
    r"(?:不要(?:使用|调用|启用)?|无需|不用|不使用|不启用|禁止|别(?:再)?使用|"
    r"not\s+use|don't\s+use|do\s+not\s+use|without\s+using)\s*"
    r"(?:\$)?personal-frontend\b",
    re.IGNORECASE,
)


def event_prompt(event: dict) -> str:
    for key in ("prompt", "user_prompt", "message"):
        value = event.get(key)
        if isinstance(value, str):
            return value
    return ""


def resolve_scenes_path(explicit: Path | None, host_root: Path) -> Path | None:
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    script_dir = Path(__file__).resolve().parent
    candidates.extend([
        script_dir.parent / "commands" / "scenes.json",
        script_dir / "scenes.json",
        host_root / "commands" / "scenes.json",
        host_root / "skills" / "frontend-core" / "scenes.json",
    ])
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def load_scenes(scenes_path: Path | None) -> dict[str, dict]:
    if scenes_path is None:
        return {}
    try:
        payload = json.loads(scenes_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    if not isinstance(payload, dict) or not isinstance(payload.get("scenes"), list):
        return {}
    result: dict[str, dict] = {}
    for entry in payload["scenes"]:
        if isinstance(entry, dict) and isinstance(entry.get("name"), str):
            name = entry["name"].strip().lower()
            if name:
                result[name] = entry
    return result


def extract_matched_scenes(prompt: str, scenes: dict[str, dict]) -> list[dict]:
    matched: list[dict] = []
    seen: set[str] = set()
    for match in SLASH_COMMAND_RE.finditer(prompt):
        cmd_name = match.group(1).lower()
        if cmd_name not in scenes or cmd_name in seen:
            continue
        prefix_window = prompt[max(0, match.start() - 32):match.start()]
        if NEGATED_COMMAND_PREFIX.search(prefix_window):
            continue
        seen.add(cmd_name)
        matched.append(scenes[cmd_name])
    return matched


def _state_file(state_dir: Path, session_id: str) -> Path:
    digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
    return state_dir / f"{digest}.json"


def arm_personal_session(state_dir: Path, session_id: str, cwd: str) -> None:
    if not session_id:
        return
    try:
        state_dir.mkdir(parents=True, exist_ok=True)
        path = _state_file(state_dir, session_id)
        payload = (
            json.dumps(
                {"armed": True, "cwd": cwd, "updated_at": time.time()},
                ensure_ascii=False,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("utf-8")
        with TemporaryDirectory(dir=state_dir, prefix=".ARM-") as staging:
            tmp = Path(staging) / path.name
            tmp.write_bytes(payload)
            tmp.replace(path)
    except OSError:
        pass


def disarm_personal_session(state_dir: Path, session_id: str) -> None:
    if not session_id:
        return
    try:
        path = _state_file(state_dir, session_id)
        if path.exists():
            path.unlink()
    except OSError:
        pass


def resolve_skill_file(host_root: Path, repo_rel: str) -> str:
    # Map "skills/<skill>/..." to "<host_root>/skills/<skill>/..." with forward slashes.
    base = host_root.as_posix().rstrip("/")
    rel = repo_rel.lstrip("/")
    return f"{base}/{rel}"


def build_scene_context(
    matched: list[dict],
    host_root: Path,
    prompt: str,
) -> tuple[str, bool]:
    names = [f"/{s['name']}" for s in matched]
    titles = "；".join(str(s.get("title", s["name"])) for s in matched)

    explicitly_negated_visual = bool(NEGATED_PERSONAL_VISUAL.search(prompt))
    has_fe_core = any(s.get("name") == "fe-core" for s in matched)
    wants_visual = any(bool(s.get("armPersonalVisual")) for s in matched)
    should_arm_visual = wants_visual and not has_fe_core and not explicitly_negated_visual

    read_files: list[str] = []
    seen_files: set[str] = set()
    gates: list[str] = []
    seen_gates: set[str] = set()

    for scene in matched:
        for rel in scene.get("readFiles") or []:
            if not isinstance(rel, str):
                continue
            if not should_arm_visual and rel.startswith("skills/personal-frontend/"):
                continue
            if rel not in seen_files:
                seen_files.add(rel)
                read_files.append(resolve_skill_file(host_root, rel))
        for gate in scene.get("gates") or []:
            if isinstance(gate, str) and gate not in seen_gates:
                seen_gates.add(gate)
                gates.append(gate)

    lines = [
        f"【Zyntax 场景命令注入：{' '.join(names)}】{titles}。",
        "开始规划或改代码前，按顺序读取以下精确上下文（按需加载，不额外读取无关文件）：",
    ]
    for path in read_files:
        lines.append(f"- `{path}`")

    if should_arm_visual:
        lines.append(
            "先尊重用户指定风格和既有设计，局部修复不换肤。新建个人界面默认采用抽象漫画分镜造型（有指向尖尾与折来折去的不规则折面轮廓、网点折线背景、斜切控件，拒绝呆板方正条条框框，不用毛玻璃与辉光），再按用途选择明暗、布局、排版、密度和配色，不锁死明黄撞色。仅在明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格。其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。"
            "视觉策略：启用 personal-frontend 强制视觉交付门禁（多视图像素网格遮罩切屏跟随项目底色（覆盖→交换→揭示）、primary/secondary/ghost/danger/icon 五类按钮、默认 CARD_HOVER 轻触声、桌面与 320–430px 实际矩形验收）。"
        )
    else:
        lines.append(
            "视觉策略：显式禁用 personal-frontend 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。"
        )

    if gates:
        lines.append("场景门禁：")
        for idx, gate in enumerate(gates, 1):
            lines.append(f"{idx}) {gate}")

    return "\n".join(lines), should_arm_visual


def _load_repo_facade_hook(host_root: Path):
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir.parent / "skills" / "repo-facade" / "scripts" / "repo_facade_hook.py",
        host_root / "skills" / "repo-facade" / "scripts" / "repo_facade_hook.py",
    ]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("_zyntax_repo_facade_router", path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
    return None


def _load_fallback_hook(host_root: Path):
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir.parent / "skills" / "personal-frontend" / "scripts" / "frontend_runtime_hook.py",
        host_root / "skills" / "personal-frontend" / "scripts" / "frontend_runtime_hook.py",
    ]
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("_zyntax_personal_fallback", path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
    return None


def handle_event(
    event: dict,
    *,
    host_root: Path = DEFAULT_HOST_ROOT,
    scenes_path: Path | None = None,
    state_dir: Path | None = None,
    enable_fallback: bool = True,
) -> dict | None:
    if not isinstance(event, dict) or event.get("hook_event_name") != "UserPromptSubmit":
        return None

    prompt = event_prompt(event)
    resolved_scenes = resolve_scenes_path(scenes_path, host_root)
    scenes = load_scenes(resolved_scenes)
    matched = extract_matched_scenes(prompt, scenes)

    cwd = str(event.get("cwd") or Path.cwd())
    session_id = str(event.get("session_id") or "")
    effective_state_dir = state_dir or (host_root / "state" / "personal-frontend-runtime")

    if matched:
        context, should_arm_visual = build_scene_context(matched, host_root, prompt)
        if should_arm_visual:
            arm_personal_session(effective_state_dir, session_id, cwd)
        else:
            disarm_personal_session(effective_state_dir, session_id)
        return {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": context,
            }
        }

    if not enable_fallback:
        return None

    facade_hook = _load_repo_facade_hook(host_root)
    if facade_hook is not None and facade_hook.matches_prompt(prompt):
        disarm_personal_session(effective_state_dir, session_id)
        skill_file = host_root / "skills" / "repo-facade" / "SKILL.md"
        return {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": facade_hook.build_context(skill_file),
            }
        }

    fallback = _load_fallback_hook(host_root)
    if fallback is None:
        return None
    fallback.SKILL_FILE = host_root / "skills" / "personal-frontend" / "SKILL.md"
    fallback.STATE_DIR = effective_state_dir
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        old_stdin = fallback.sys.stdin
        try:
            fallback.sys.stdin = io.StringIO(json.dumps(event, ensure_ascii=False))
            fallback.main()
        finally:
            fallback.sys.stdin = old_stdin
    raw = buf.getvalue().strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--host-root", type=Path, default=DEFAULT_HOST_ROOT)
    parser.add_argument("--scenes-file", type=Path, default=None)
    parser.add_argument("--state-dir", type=Path, default=None)
    parser.add_argument("--no-fallback", action="store_true")
    args = parser.parse_args(argv)

    try:
        event = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0

    result = handle_event(
        event,
        host_root=args.host_root,
        scenes_path=args.scenes_file,
        state_dir=args.state_dir,
        enable_fallback=not args.no_fallback,
    )
    if result is not None:
        print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
