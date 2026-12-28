"""Unit tests for the integrated skills/repo-facade pipeline and /fe-facade command."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPO_ROOT / "skills" / "repo-facade"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
TEMPLATES_DIR = SKILL_ROOT / "templates"
SHELL = shutil.which("pwsh") or shutil.which("powershell")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

facade_rules = _load("rf_facade_rules", SCRIPTS_DIR / "facade_rules.py")
repo_facade_hook = _load("rf_repo_facade_hook", SCRIPTS_DIR / "repo_facade_hook.py")
audit_repo = _load("rf_audit_repo", SCRIPTS_DIR / "audit_repo.py")
render_assets = _load("rf_render_assets", SCRIPTS_DIR / "render_assets.py")
generate_facade = _load("rf_generate_facade", SCRIPTS_DIR / "generate_facade.py")
verify_facade = _load("rf_verify_facade", SCRIPTS_DIR / "verify_facade.py")
run_pipeline = _load("rf_run_pipeline", SCRIPTS_DIR / "run_pipeline.py")
runtime_hook = _load("rf_runtime_hook", REPO_ROOT / "scripts" / "zyntax_runtime_hook.py")
frontend_hook = _load(
    "rf_frontend_hook",
    REPO_ROOT / "skills" / "personal-frontend" / "scripts" / "frontend_runtime_hook.py",
)


SAMPLE_PROFILE = {
    "owner": "17hwliao",
    "repo": "sample-facade",
    "default_branch": "main",
    "display_name": "SampleFacade 门面样例",
    "h1_title": "SampleFacade｜产品级开源仓库门面样例",
    "tagline": "本地优先、零配置开箱即用的跨端效率助手",
    "description": "SampleFacade｜本地优先的跨端效率助手，内置多场景模板、离线校验、自动构建与可复现校验包",
    "homepage": "https://github.com/17hwliao/sample-facade/releases/latest",
    "license": "Apache-2.0",
    "version": "v1.2.0",
    "category": "desktop-app",
    "theme": {"preset": "emerald", "accent": "#18745a", "mark_glyph": "SF"},
    "topics": [
        "sample-facade", "local-first", "productivity", "desktop-app", "cross-platform",
        "automation", "developer-tools", "open-source", "python", "cli",
        "windows", "macos", "linux", "workflow", "privacy", "security",
    ],
    "lead_summary": "面向个人开发者的开源本地效率助手，支持一键初始化、离线验证与可复现打包发布，开箱即用。",
    "cta_links": [
        {"label": "下载最新稳定版", "href": "https://github.com/17hwliao/sample-facade/releases/latest", "primary": True},
        {"label": "快速上手", "href": "#start"},
        {"label": "常见问题", "href": "#faq"},
        {"label": "English", "href": "#english"},
    ],
    "highlights": [
        {"scenario": "开箱即用", "capability": "零配置默认模板，一条命令完成初始化与验收。"},
        {"scenario": "本地隐私", "capability": "所有凭据与日志留在本地，发布前自动扫描密钥泄漏。"},
        {"scenario": "可复现构建", "capability": "固定时间戳归档并输出双层 SHA-256 校验清单。"},
    ],
    "quick_start": {
        "intro": "克隆仓库并执行本地检查：",
        "shell": "bash",
        "commands": ["git clone https://github.com/17hwliao/sample-facade.git", "cd sample-facade && python run.py"],
    },
    "security_boundaries": [
        {"stage": "构建", "evidence": "固定时间戳 ZIP + SHA256SUMS.txt", "fallback": "校验失败立即中止发布"},
    ],
    "faq": [
        {"question": "SampleFacade 支持离线使用吗？", "answer": "完全支持，核心能力不依赖任何云端账号。"},
        {"question": "为什么构建时提示检测到敏感凭据？", "answer": "内置 release_guard 会拦截包含 sk-* 或 Token 的文件。"},
        {"question": "如何核验下载包是否被篡改？", "answer": "比对 Release 附件中的 SHA256SUMS.txt 即可。"},
    ],
    "english_overview": "**SampleFacade** is an Apache-2.0 licensed, local-first cross-platform productivity utility with deterministic packaging, built-in secret scanning, and automated verification.",
}


class RepoFacadeSkillTests(unittest.TestCase):
    def test_end_to_end_generate_verify_and_100pt_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            profile_path = tmp_path / "sample.json"
            profile_path.write_text(json.dumps(SAMPLE_PROFILE, ensure_ascii=False, indent=2), encoding="utf-8")
            staging_dir = tmp_path / "staging"

            generate_facade.generate_staging_bundle(profile_path, staging_dir, TEMPLATES_DIR)

            png_path = staging_dir / "docs" / "assets" / "social-preview.png"
            self.assertEqual(verify_facade.read_png_size(png_path), (1280, 640))

            ok, errors, _ = verify_facade.verify_staging(staging_dir, profile_path)
            self.assertTrue(ok, f"Unexpected errors: {errors}")

            (staging_dir / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
            wf = staging_dir / ".github" / "workflows"
            wf.mkdir(parents=True, exist_ok=True)
            (wf / "ci.yml").write_text("name: CI\n", encoding="utf-8")

            res = audit_repo.audit_local_repo(staging_dir, SAMPLE_PROFILE)
            self.assertEqual(res.total_score, 100, f"Missing actions: {res.missing_actions}")
            self.assertIn("S", res.grade)

    def test_stdlib_png_fallback_produces_valid_1280x640(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            png_path = Path(tmp) / "social-preview.png"
            backend = render_assets.render_social_preview(SAMPLE_PROFILE, png_path, force_stdlib=True)
            self.assertEqual(backend, "stdlib")
            self.assertEqual(verify_facade.read_png_size(png_path), (1280, 640))

    def test_verify_blocks_blackhat_secrets_and_topic_overflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad = dict(SAMPLE_PROFILE)
            bad["topics"] = [f"topic-{i:02d}" for i in range(21)]
            profile_path = tmp_path / "bad.json"
            profile_path.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            staging_dir = tmp_path / "staging"
            generate_facade.generate_staging_bundle(profile_path, staging_dir, TEMPLATES_DIR)

            readme = staging_dir / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8")
                + '\n<span style="display:none">spam</span>\nsk-1234567890abcdefghijklmno\n',
                encoding="utf-8",
            )
            ok, errors, _ = verify_facade.verify_staging(staging_dir, profile_path)
            self.assertFalse(ok)
            joined = "\n".join(errors)
            self.assertIn("White-hat SEO violation", joined)
            self.assertIn("Secret leak detected", joined)
            self.assertIn("20-tag limit", joined)

    def test_release_guard_deterministic_and_blocks_leaks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "app.py").write_text("print('ok')\n", encoding="utf-8")
            for out_name in ("dist1", "dist2"):
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(TEMPLATES_DIR / "release_guard.py"),
                        "--root", str(tmp_path),
                        "--name", "demo",
                        "--version", "v1.0.0",
                        "--include", "app.py",
                        "--out-dir", out_name,
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
            h1 = (tmp_path / "dist1" / "SHA256SUMS.txt").read_text(encoding="utf-8")
            h2 = (tmp_path / "dist2" / "SHA256SUMS.txt").read_text(encoding="utf-8")
            self.assertEqual(h1, h2)

            (tmp_path / "leak.txt").write_text("ghp_1234567890abcdef1234567890abcdef1234\n", encoding="utf-8")
            proc_leak = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(TEMPLATES_DIR / "release_guard.py"),
                    "--root", str(tmp_path),
                    "--name", "demo",
                    "--version", "v1.0.1",
                    "--include", "app.py", "leak.txt",
                    "--scan-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_leak.returncode, 2)

    def test_natural_language_repo_upgrade_auto_triggers_without_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_dir = root / "state"
            # Even if personal-frontend was previously armed, saying "我的仓库升级" must route to repo-facade and disarm visual
            runtime_hook.arm_personal_session(state_dir, "facade-nl", str(root))

            for prompt in (
                "帮我做一下我的仓库升级",
                "把当前 GitHub 仓库升级成产品级门面",
                "升级我的全部仓库，优化封面图和 SEO",
                "给我做一下仓库门面体检",
            ):
                with self.subTest(prompt=prompt):
                    res = runtime_hook.handle_event(
                        {
                            "prompt": prompt,
                            "cwd": str(root),
                            "session_id": "facade-nl",
                            "hook_event_name": "UserPromptSubmit",
                        },
                        host_root=root / "host",
                        scenes_path=REPO_ROOT / "commands" / "scenes.json",
                        state_dir=state_dir,
                        enable_fallback=True,
                    )
                    self.assertIsNotNone(res)
                    ctx = res["hookSpecificOutput"]["additionalContext"]
                    self.assertIn("repo-facade 自动门面升级链路", ctx)
                    self.assertIn("repo-facade", ctx)
                    self.assertIn("显式禁用 `personal-frontend`", ctx)
                    self.assertNotIn("personal-frontend 运行时门禁", ctx)

            # Negated or unrelated upgrade prompts must NOT trigger repo-facade
            for non_prompt in (
                "不要使用 repo-facade 做仓库升级",
                "升级一下 package.json 里的依赖版本",
                "修复数据库迁移",
            ):
                with self.subTest(non_prompt=non_prompt):
                    res = runtime_hook.handle_event(
                        {
                            "prompt": non_prompt,
                            "cwd": str(root),
                            "session_id": "facade-nl-neg",
                            "hook_event_name": "UserPromptSubmit",
                        },
                        host_root=root / "host",
                        scenes_path=REPO_ROOT / "commands" / "scenes.json",
                        state_dir=state_dir,
                        enable_fallback=True,
                    )
                    if res is not None:
                        self.assertNotIn("repo-facade 自动门面升级链路", res["hookSpecificOutput"]["additionalContext"])

    def test_run_pipeline_blocks_path_traversal_repo_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for bad_repo in ("../escape", "a/b", r"a\b", "..", ".", "CON", "repo.", ""):
                with self.subTest(bad_repo=bad_repo):
                    bad_prof = dict(SAMPLE_PROFILE, repo=bad_repo)
                    prof_path = tmp_path / "bad.json"
                    prof_path.write_text(json.dumps(bad_prof, ensure_ascii=False), encoding="utf-8")
                    buf = io.StringIO()
                    with contextlib.redirect_stderr(buf):
                        ok, res = run_pipeline.run_for_profile(prof_path, SKILL_ROOT, tmp_path / "out")
                    self.assertFalse(ok)
                    self.assertIsNone(res)
                    self.assertIn("Unsafe repository name", buf.getvalue())
            self.assertFalse((tmp_path / "escape").exists())

    def test_stdlib_placeholder_emits_verify_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            prof_path = tmp_path / "sample.json"
            prof_path.write_text(json.dumps(SAMPLE_PROFILE, ensure_ascii=False), encoding="utf-8")
            staging_dir = tmp_path / "staging"
            generate_facade.generate_staging_bundle(prof_path, staging_dir, TEMPLATES_DIR)
            render_assets.render_social_preview(
                SAMPLE_PROFILE,
                staging_dir / "docs" / "assets" / "social-preview.png",
                force_stdlib=True,
            )
            ok, errors, warnings = verify_facade.verify_staging(staging_dir, prof_path)
            self.assertTrue(ok, errors)
            self.assertTrue(any("stdlib placeholder" in w for w in warnings), warnings)

    def test_merge_readme_slots_preserves_existing_content_and_updates_idempotently(self) -> None:
        existing = "# Existing Project\n\nCustom compliance notice that must never be lost.\n"
        merged1 = generate_facade.merge_readme_slots(existing, SAMPLE_PROFILE)
        self.assertIn("Custom compliance notice that must never be lost.", merged1)
        self.assertIn("<!-- repo-facade:faq:start -->", merged1)
        self.assertIn("## 常见问题（FAQ）", merged1)
        self.assertIn("<!-- repo-facade:english:start -->", merged1)
        self.assertIn("## English Overview", merged1)

        updated_profile = dict(SAMPLE_PROFILE, english_overview="**SampleFacade v2** updated bilingual overview text for idempotent slot refresh testing.")
        merged2 = generate_facade.merge_readme_slots(merged1, updated_profile)
        self.assertIn("Custom compliance notice that must never be lost.", merged2)
        self.assertIn("SampleFacade v2", merged2)
        self.assertEqual(merged2.count("<!-- repo-facade:faq:start -->"), 1)
        self.assertEqual(merged2.count("<!-- repo-facade:english:start -->"), 1)

    def test_personal_frontend_hook_decoupled_when_repo_facade_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            isolated_skill = root / "skills" / "personal-frontend" / "SKILL.md"
            isolated_skill.parent.mkdir(parents=True)
            isolated_skill.write_text("# personal\n", encoding="utf-8")

            payload = {
                "prompt": "帮我做一下我的仓库升级",
                "cwd": str(root),
                "session_id": "decoupled",
                "hook_event_name": "UserPromptSubmit",
            }
            out = io.StringIO()
            with (
                patch.object(frontend_hook, "SKILL_FILE", isolated_skill),
                patch.object(frontend_hook, "STATE_DIR", root / "state"),
                patch.object(frontend_hook, "looks_like_personal_workspace", return_value=False),
                patch.object(frontend_hook.sys, "stdin", io.StringIO(json.dumps(payload))),
                contextlib.redirect_stdout(out),
            ):
                self.assertEqual(frontend_hook.main(), 0)
            self.assertEqual(out.getvalue().strip(), "")

    @unittest.skipUnless(SHELL, "PowerShell is required for .ps1 script tests")
    def test_sync_about_and_apply_staging_ps1_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            prof_path = tmp_path / "sample.json"
            prof_path.write_text(json.dumps(SAMPLE_PROFILE, ensure_ascii=False), encoding="utf-8")
            staging_dir = tmp_path / "staging"
            generate_facade.generate_staging_bundle(prof_path, staging_dir, TEMPLATES_DIR)

            # 1. sync_github_about.ps1 supports -DryRun and rejects -DryRun + -Apply
            sync_script = str(SCRIPTS_DIR / "sync_github_about.ps1")
            meta_json = str(staging_dir / "ABOUT_METADATA.json")
            dry = subprocess.run(
                [SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", sync_script, "-Metadata", meta_json, "-DryRun"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=30,
            )
            self.assertEqual(dry.returncode, 0, (dry.stdout or "") + (dry.stderr or ""))
            conflict = subprocess.run(
                [SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", sync_script, "-Metadata", meta_json, "-DryRun", "-Apply"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=30,
            )
            self.assertNotEqual(conflict.returncode, 0)

            # 2. apply_staging.ps1 rejects unsafe branch names and aborts when git checkout fails
            apply_script = str(SCRIPTS_DIR / "apply_staging.ps1")
            fake_repo = tmp_path / "fake-git-repo"
            (fake_repo / ".git").mkdir(parents=True)
            bad_branch = subprocess.run(
                [SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", apply_script,
                 "-Staging", str(staging_dir), "-TargetRepo", str(fake_repo), "-Branch", "../evil", "-DryRun"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=30,
            )
            self.assertNotEqual(bad_branch.returncode, 0)

            # Invalid git repo (.git empty dir) must abort before copying any files
            failed_git = subprocess.run(
                [SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", apply_script,
                 "-Staging", str(staging_dir), "-TargetRepo", str(fake_repo), "-Apply"],
                capture_output=True, encoding="utf-8", errors="replace", timeout=30,
            )
            self.assertNotEqual(failed_git.returncode, 0)
            self.assertFalse((fake_repo / "tools" / "release_guard.py").exists())

    @unittest.skipUnless(SHELL, "PowerShell is required for install.ps1 tests")
    def test_install_ps1_custom_skills_root_rewrites_skill_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            host_root = Path(tmp).resolve() / "custom-host"
            skills_root = host_root / "custom-skills"
            proc = subprocess.run(
                [
                    SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(REPO_ROOT / "scripts" / "install.ps1"),
                    "-Target", "Custom", "-SkillsRoot", str(skills_root), "-Mode", "Copy",
                ],
                capture_output=True, encoding="utf-8", errors="replace", timeout=60,
            )
            self.assertEqual(proc.returncode, 0, (proc.stdout or "") + (proc.stderr or ""))
            rf_hook = (skills_root / "repo-facade" / "scripts" / "repo_facade_hook.py").read_text(encoding="utf-8")
            self.assertIn(f'Path("{skills_root.as_posix()}")', rf_hook)
            self.assertNotIn(".codex", rf_hook)
            self.assertEqual(list(skills_root.rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
