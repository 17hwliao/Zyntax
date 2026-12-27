#!/usr/bin/env python3
"""One-command local-first orchestrator for the repo-facade skill pipeline.

Writes staging bundles and reports into --out-root (defaults to current working directory)
so running from a globally installed skill directory never mutates the skill installation.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from audit_repo import audit_local_repo, render_markdown_report
from facade_rules import resolve_confined_child, safe_repo_name
from generate_facade import generate_staging_bundle
from verify_facade import verify_staging


def run_for_profile(
    profile_path: Path,
    skill_root: Path,
    out_root: Path,
    *,
    merge_readme_path: Path | None = None,
) -> tuple[bool, object]:
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    try:
        repo = safe_repo_name(profile.get("repo"))
        staging_dir = resolve_confined_child(out_root / "staging", repo)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return False, None

    generate_staging_bundle(
        profile_path,
        staging_dir,
        skill_root / "templates",
        merge_readme_path=merge_readme_path,
    )

    ok, errors, warnings = verify_staging(staging_dir, profile_path)
    for w in warnings:
        print(f"[{repo}] WARN: {w}")
    if not ok:
        for e in errors:
            print(f"[{repo}] FAIL: {e}", file=sys.stderr)
        return False, None

    audit_result = audit_local_repo(staging_dir, profile)
    print(
        f"[{repo}] PASS -> {staging_dir} | "
        f"Score: {audit_result.total_score}/{audit_result.max_score} ({audit_result.grade})"
    )
    return True, audit_result


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local repo-facade generation and verification pipeline.")
    parser.add_argument("--profile", help="Single profile JSON path.")
    parser.add_argument("--profiles-dir", help="Directory containing *.json profiles to process.")
    parser.add_argument("--out-root", default=".", help="Workspace root where staging/ and reports/ are written.")
    parser.add_argument("--report", help="Optional Markdown report path for staged audit scores.")
    parser.add_argument("--merge-readme", help="Optional existing README.md to preserve when running single profile.")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parents[1]
    out_root = Path(args.out_root).resolve()

    if args.profiles_dir:
        profile_paths = sorted(Path(args.profiles_dir).resolve().glob("*.json"))
    elif args.profile:
        profile_paths = [Path(args.profile).resolve()]
    else:
        parser.error("Specify --profile <path> or --profiles-dir <dir>.")

    if not profile_paths:
        print("FAIL: No profile JSON files found.", file=sys.stderr)
        return 1

    merge_path = Path(args.merge_readme).resolve() if args.merge_readme else None
    results = []
    all_ok = True
    for p in profile_paths:
        ok, res = run_for_profile(
            p,
            skill_root,
            out_root,
            merge_readme_path=merge_path if len(profile_paths) == 1 else None,
        )
        if not ok:
            all_ok = False
        elif res is not None:
            results.append(res)

    if results and args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            render_markdown_report(results, "Staging 门面产物 100 分验收报告"),
            encoding="utf-8",
            newline="\n",
        )
        print(f"OK: Wrote staging audit report -> {report_path}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
