#!/usr/bin/env python3
"""Validate Zyntax slash routing and grade candidate text without executing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import zyntax_runtime_hook as hook
else:
    import zyntax_runtime_hook as hook


def strings(obj, *fields):
    if not isinstance(obj, dict):
        raise ValueError("expected an object")
    for field in fields:
        if not isinstance(obj.get(field), str) or not obj[field].strip():
            raise ValueError(f"{field}: expected a non-empty string")


def validate(case, scenes):
    strings(case, "id", "title", "command", "prompt", "buggyCode", "referenceSolution")
    if case["command"] not in scenes:
        raise ValueError(f"unknown command {case['command']}")
    for field in ("expectedFiles", "rubric"):
        if not isinstance(case.get(field), list) or not case[field]:
            raise ValueError(f"{field}: expected a non-empty array")
    for path in case["expectedFiles"]:
        if (not isinstance(path, str) or not path.startswith("skills/") or
                any(part in ("", ".", "..") for part in path.split("/")) or "\\" in path):
            raise ValueError(f"expectedFiles: invalid relative path {path!r}")
    seen = set()
    for rule in case["rubric"]:
        strings(rule, "id", "description", "kind", "pattern")
        if rule["id"] in seen:
            raise ValueError(f"duplicate rubric id {rule['id']}")
        seen.add(rule["id"])
        if rule["kind"] not in ("must_match", "must_not_match"):
            raise ValueError(f"invalid rubric kind {rule['kind']}")
        try:
            re.compile(rule["pattern"], re.MULTILINE)
        except (re.error, OverflowError) as exc:
            raise ValueError(f"invalid pattern for {rule['id']}: {exc}") from exc


def load_cases(root):
    scene_path = root / "commands/scenes.json"
    folder = root / "evals/cases"
    for path in (scene_path, folder):
        path.resolve(strict=True).relative_to(root)
    scenes = hook.load_scenes(scene_path)
    if not scenes:
        raise ValueError(f"missing or invalid scenes: {scene_path}")
    cases = {}
    for path in sorted(folder.glob("*.json")):
        try:
            path.resolve(strict=True).relative_to(folder.resolve())
            raw = path.read_bytes()
            if b"\r" in raw:
                raise ValueError("expected LF line endings")
            case = json.loads(raw.decode("utf-8"))
            validate(case, scenes)
            if case["id"] in cases:
                raise ValueError(f"duplicate case id {case['id']}")
            cases[case["id"]] = case
        except (OSError, ValueError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
    if not cases:
        raise ValueError(f"no eval cases in {folder}")
    return cases


COMMENTS = re.compile(
    r"""(?P<comment>/\*.*?\*/|<!--.*?-->|(?<!:)//[^\n]*)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`""",
    re.S,
)


def strip_comments(text):
    return COMMENTS.sub(lambda m: "\n" * m[0].count("\n") if m["comment"] else m[0], text)


def grade(case, candidate):
    cleaned = strip_comments(candidate)
    results = []
    for rule in case["rubric"]:
        matched = bool(re.search(rule["pattern"], cleaned, re.MULTILINE))
        results.append(dict(id=rule["id"], description=rule["description"],
                            passed=matched == (rule["kind"] == "must_match")))
    return dict(id=case["id"], passed=all(r["passed"] for r in results), results=results)


def check_case(root, case):
    # An empty session id prevents the hook from arming/disarming any user state.
    event = {"hook_event_name": "UserPromptSubmit", "prompt": case["prompt"]}
    output = hook.handle_event(event, host_root=root, scenes_path=root / "commands/scenes.json",
                               enable_fallback=False)
    context = (output or {}).get("hookSpecificOutput", {}).get("additionalContext", "")
    errors = []
    if not context.startswith(f"【Zyntax 场景命令注入：/{case['command']}】"):
        errors.append(f"expected only /{case['command']}")
    for path in case["expectedFiles"]:
        if f"`{(root / path).as_posix()}`" not in context.replace("\\", "/"):
            errors.append(f"missing route {path}")
    if grade(case, case["buggyCode"])["passed"]:
        errors.append("buggyCode passed all rules")
    for rule in grade(case, case["referenceSolution"])["results"]:
        if not rule["passed"]:
            errors.append(f"referenceSolution failed {rule['id']}")
    return dict(id=case["id"], passed=not errors, errors=errors)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--grade", type=Path)
    parser.add_argument("--case")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if (args.grade is None) != (args.case is None):
        parser.error("--grade and --case must be used together")
    try:
        root = args.repo_root.resolve(strict=True)
        cases = load_cases(root)
        if args.grade:
            if args.case not in cases:
                raise ValueError(f"unknown case {args.case}")
            report = grade(cases[args.case], args.grade.read_text(encoding="utf-8-sig"))
            if args.json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                print(report["id"])
                for row in report["results"]:
                    print("PASS" if row["passed"] else "FAIL", row["id"], row["description"])
            return int(not report["passed"])
        if args.list:
            rows = [{k: c[k] for k in ("id", "command", "title")} for c in cases.values()]
            if args.json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            else:
                for row in rows:
                    print("{id} /{command} {title}".format(**row))
            return 0
        reports = [check_case(root, case) for case in cases.values()]
        passed = sum(row["passed"] for row in reports)
        if args.json:
            print(json.dumps(reports, ensure_ascii=False, indent=2))
        else:
            for row in reports:
                print("PASS" if row["passed"] else "FAIL", row["id"], *row["errors"])
            print(f"evals: {passed}/{len(reports)} passed (route, buggy rejection, reference)")
        return int(passed != len(reports))
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"evals: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
