import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import install

ROOT = Path(__file__).resolve().parents[1]


class PythonInstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="zyntax-install-")
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.host = self.base / "测试 & host"
        self.skills = self.host / "alternative"
        self.repo = self.base / "fixture"
        self.source = self.repo / "skills/example"
        self.source.mkdir(parents=True)
        self.manifest = self.repo / "skills.json"
        self.entries = [{"name": "example", "path": "skills/example"}]
        self.save()
        (self.repo / "LICENSE").write_bytes(b"license")
        (self.source / "SKILL.md").write_bytes(b"~/.codex/skills/example")
        self.prompts = self.repo / "commands/prompts"
        self.prompts.mkdir(parents=True)
        (self.prompts / "fe-test.md").write_bytes(b"~/.codex/skills/example and ~/.codex")
        self.args = ["--repo-root", str(self.repo), "--skills-root", str(self.skills)]

    def save(self):
        self.manifest.write_bytes(json.dumps({"skills": self.entries}).encode())

    def invoke(self, *args, expected=0):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            code = install.main([*self.args, *args])
        self.assertEqual(code, expected, buf.getvalue())
        return buf.getvalue()

    def test_real_cli_dry_run_and_copy(self):
        cmd = [sys.executable, "-B", ROOT / "scripts/install.py", "--target", "custom",
               "--skills-root", self.skills, "--install-commands"]
        for flags in (["--dry-run"], []):
            result = subprocess.run(cmd + flags, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.host.exists(), not flags)
        self.assertEqual(len(list((self.host / "commands").glob("fe-*.md"))), 7)
        prompt = (self.host / "commands/fe-ui.md").read_text(encoding="utf-8")
        self.assertIn(self.skills.as_posix() + "/personal-frontend/references/visual-gate-checklist.md", prompt)
        hook = (self.skills / "personal-frontend/scripts/frontend_runtime_hook.py").read_text(encoding="utf-8")
        self.assertIn(f'Path("{self.skills.as_posix()}")', hook)
        self.assertNotIn(".codex", hook)
        self.assertEqual((self.skills / "frontend-core/LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_host_defaults_and_commands(self):
        for target, folder, command in [
            ("codex", ".codex", "prompts/fe-test.md"),
            ("antigravity", ".gemini/config", "skills/fe-test/SKILL.md"),
            ("claude", ".claude", "commands/fe-test.md"),
        ]:
            with self.subTest(target=target), mock.patch.object(Path, "home", return_value=self.base):
                self.args = ["--repo-root", str(self.repo)]
                self.invoke("--target", target, "--mode", "copy", "--install-commands")
                host = self.base / folder
                expected = "~/.codex" if target == "codex" else host.as_posix()
                self.assertEqual((host / command).read_text(encoding="utf-8"),
                                 f"{expected}/skills/example and {expected}")
                self.assertFalse(install.linked(host / "skills/example"))

    def test_custom_all_rewrites_and_binary(self):
        for ext in ("md", "py", "yaml", "json"):
            (self.source / f"data.{ext}").write_bytes(
                b'\xef\xbb\xbf~/.codex/skills ~/.codex Path.home() / ".codex"')
        (self.source / "asset.wav").write_bytes(b"\xff\x00")
        self.invoke("--target", "custom")
        dest = self.skills / "example"
        for path in dest.glob("data.*"):
            self.assertEqual(path.read_bytes(), (
                f'{self.skills.as_posix()} {self.host.as_posix()} Path("{self.host.as_posix()}")'
            ).encode())
        self.assertEqual((dest / "asset.wav").read_bytes(), b"\xff\x00")

    def test_invalid_modes_and_missing_root(self):
        for target in ("custom", "antigravity", "claude"):
            self.invoke("--target", target, "--mode", "link", expected=1)
        self.args = ["--repo-root", str(self.repo)]
        self.invoke("--target", "custom", expected=1)
        self.assertFalse(self.host.exists())

    def test_link_repeated_and_rollback_never_deletes_source(self):
        self.invoke()
        dest = self.skills / "example"
        self.assertTrue(install.linked(dest))
        self.assertTrue(dest.samefile(self.source))
        self.assertIn("already linked", self.invoke())
        self.skills = self.host / "other"
        self.args[-1] = str(self.skills)
        original = install.install_item

        def fail_late(*args):
            original(*args)
            if args[0].kind == "prompt":
                raise OSError("forced failure")

        with mock.patch.object(install, "install_item", side_effect=fail_late):
            self.invoke("--install-commands", expected=1)
        self.assertFalse(self.skills.exists())
        self.assertTrue((dest / "SKILL.md").is_file())

    def test_conflicts_dry_run_and_backup(self):
        args = ["--target", "custom", "--install-commands"]
        self.invoke(*args)
        skill = self.skills / "example/SKILL.md"
        command = self.host / "commands/fe-test.md"
        skill.write_bytes(b"previous skill")
        command.write_bytes(b"previous prompt")
        self.invoke(*args, expected=1)
        self.invoke(*args, "--backup-existing", "--dry-run")
        self.assertFalse((self.host / "skill-backups").exists())
        self.assertEqual(skill.read_bytes(), b"previous skill")
        self.assertEqual(command.read_bytes(), b"previous prompt")
        self.invoke(*args, "--backup-existing")
        backup, = (self.host / "skill-backups").iterdir()
        self.assertRegex(backup.name, r"^\d{8}-\d{6}$")
        self.assertEqual((backup / "example/SKILL.md").read_bytes(), b"previous skill")
        self.assertEqual((backup / "commands/fe-test.md").read_bytes(), b"previous prompt")

    def test_command_conflict_preflight(self):
        command = self.host / "commands/fe-test.md"
        command.parent.mkdir(parents=True)
        command.write_bytes(b"old")
        self.invoke("--target", "custom", "--install-commands", expected=1)
        self.assertFalse(self.skills.exists())
        self.assertEqual(command.read_bytes(), b"old")

    def test_late_failure_restores_skill_and_command_directory(self):
        args = ["--target", "antigravity", "--install-commands"]
        self.invoke(*args)
        skill = self.skills / "example/SKILL.md"
        command = self.skills / "fe-test/SKILL.md"
        skill.write_bytes(b"old")
        command.write_bytes(b"customized")
        original = install.install_item

        def fail(*params):
            original(*params)
            if params[0].kind == "command-skill":
                raise OSError("simulated write failure")

        with mock.patch.object(install, "install_item", side_effect=fail):
            self.assertIn("simulated", self.invoke(*args, "--backup-existing", expected=1))
        self.assertEqual(skill.read_bytes(), b"old")
        self.assertEqual(command.read_bytes(), b"customized")
        self.assertFalse((self.host / "skill-backups").exists())

    def test_copy_failure_restores_original(self):
        self.skills.mkdir(parents=True)
        dest = self.skills / "example"
        dest.write_bytes(b"original file")
        with mock.patch.object(shutil, "copytree", side_effect=OSError("disk full")):
            self.invoke("--mode", "copy", "--backup-existing", expected=1)
        self.assertEqual(dest.read_bytes(), b"original file")

    def test_names_overlap_and_escape(self):
        for name in ("..", "a/b", "a\\b", "x:", "bad ", "", "CON", "a."):
            self.entries[0]["name"] = name
            self.save()
            self.invoke(expected=1)
        self.entries[0]["name"] = "example"
        self.entries.append(dict(self.entries[0], name="EXAMPLE"))
        self.save()
        self.invoke(expected=1)
        self.entries.pop()
        self.save()
        for path in (self.source.parent, self.source / "nested"):
            self.invoke("--skills-root", str(path), "--backup-existing", expected=1)
        self.entries[0]["path"] = "../outside"
        self.save()
        self.invoke(expected=1)
        self.assertFalse(self.host.exists())

    def test_links_cannot_redirect_copy_commands_or_backups(self):
        outside = self.base / "outside"
        outside.mkdir()
        self.host.mkdir()
        install.create_link(outside, self.host / "commands")
        self.invoke("--install-commands", "--target", "custom", expected=1)
        self.skills.mkdir()
        (self.skills / "example").mkdir()
        install.create_link(outside, self.host / "skill-backups")
        self.invoke("--backup-existing", expected=1)
        install.create_link(outside, self.source / "nested")
        self.assertIn("Unsafe source", self.invoke("--mode", "copy", expected=1))
        self.assertEqual(list(outside.iterdir()), [])

    def test_missing_or_empty_prompts(self):
        prompt = self.prompts / "fe-test.md"
        prompt.write_bytes(b" ")
        self.invoke("--install-commands", expected=1)
        prompt.unlink()
        self.invoke("--install-commands", expected=1)
        self.assertFalse(self.host.exists())
