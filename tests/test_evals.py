import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts import run_evals as runner

ROOT = Path(__file__).resolve().parents[1]


class EvalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="zyntax-evals-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        (self.root / "commands").mkdir()
        shutil.copyfile(ROOT / "commands/scenes.json", self.root / "commands/scenes.json")
        self.folder = self.root / "evals/cases"
        self.folder.mkdir(parents=True)
        self.path = self.folder / "sample.json"
        self.case = json.loads(next((ROOT / "evals/cases").glob("01-*.json")).read_bytes())

    def cli(self, *args, expected=0):
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/run_evals.py",
                                 "--repo-root", self.root, *args], capture_output=True,
                                encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def save(self, **fields):
        self.path.write_bytes(json.dumps({**self.case, **fields}).encode())

    def test_real_cases_route_and_grade(self):
        cases = runner.load_cases(ROOT)
        self.assertEqual(len(cases), 9)
        for case in cases.values():
            with self.subTest(case=case["id"]):
                self.assertEqual(runner.check_case(ROOT, case)["errors"], [])
                self.assertFalse(runner.grade(case, case["buggyCode"])["passed"])
                self.assertTrue(runner.grade(case, case["referenceSolution"])["passed"])

    def test_folded_case_rejects_independent_regressions(self):
        case = runner.load_cases(ROOT)["folded-manga-safe-box"]
        good = case["referenceSolution"]
        for bad in (good + '<svg preserveAspectRatio="none"/>',
                    good.replace("40px", "0"), good.replace(":focus-visible", ":hover"),
                    good.replace("ResizeObserver", "MutationObserver"),
                    good.replace("var(--pf-surface)", "#03050a"),
                    good.replace("outline:", "clip-path:polygon(0 0, 1px 1px, 0 2px);outline:")):
            self.assertFalse(runner.grade(case, bad)["passed"])

    def test_invalid_schema_and_patterns(self):
        rule = self.case["rubric"][0]
        invalid = [{"prompt": ""}, {"title": 0}, {"command": "fe-unknown"},
                   {"expectedFiles": []}, {"expectedFiles": ["skills/../bad"]},
                   {"rubric": []}, {"rubric": [rule, rule]}, {"rubric": [None]},
                   {"rubric": [dict(rule, kind="unknown")]}, {"rubric": [dict(rule, pattern="[")]}]
        for fields in invalid:
            with self.subTest(fields=fields):
                self.save(**fields)
                with self.assertRaisesRegex(ValueError, "sample.json"):
                    runner.load_cases(self.root)

    def test_empty_duplicate_and_encoding(self):
        self.assertIn("no eval cases", self.cli(expected=1))
        self.save()
        other = self.folder / "duplicate.json"
        other.write_bytes(self.path.read_bytes())
        self.assertIn("duplicate case id", self.cli("--check", expected=1))
        other.write_bytes(b"\xef\xbb\xbf{}")
        with self.assertRaises(ValueError):
            runner.load_cases(self.root)
        other.write_bytes(b"{}\r\n")
        with self.assertRaisesRegex(ValueError, "LF"):
            runner.load_cases(self.root)

    def test_detects_false_accept_and_false_reject(self):
        self.save(buggyCode=self.case["referenceSolution"], referenceSolution=self.case["buggyCode"])
        output = self.cli("--check", expected=1)
        self.assertIn("buggyCode passed", output)
        self.assertIn("referenceSolution failed", output)

    def test_wrong_route_missing_path_and_no_state(self):
        for prompt in ("不要使用 /fe-async", "/fe-app", "/fe-async /fe-ui"):
            self.save(prompt=prompt)
            self.assertIn("expected only /fe-async", self.cli(expected=1))
        self.save(expectedFiles=["skills/frontend-core/references/async-lifecycle"])
        self.assertIn("missing route", self.cli(expected=1))
        self.assertFalse((self.root / "state").exists())

    def test_list_and_grade_cli(self):
        self.save()
        key = self.case["id"]
        self.assertEqual(json.loads(self.cli("--list", "--json"))[0]["id"], key)
        file = self.root / "answer.js"
        file.write_bytes(self.case["referenceSolution"].encode())
        report = json.loads(self.cli("--grade", file, "--case", key, "--json"))
        self.assertTrue(report["passed"])
        self.assertEqual(len(report["results"]), len(self.case["rubric"]))
        file.write_bytes(self.case["buggyCode"].encode())
        self.assertIn("FAIL", self.cli("--grade", file, "--case", key, expected=1))
        self.assertIn("unknown case", self.cli("--grade", file, "--case", "bad", expected=1))
        self.cli("--grade", file, expected=2)

    def test_multiline_and_forbidden(self):
        self.save(rubric=[dict(id="allow", kind="must_match", description="safe", pattern="^safe$"),
                          dict(id="deny", kind="must_not_match", description="unsafe", pattern="^unsafe$")])
        case = next(iter(runner.load_cases(self.root).values()))
        self.assertTrue(runner.grade(case, "prefix\nsafe")["passed"])
        self.assertFalse(runner.grade(case, "safe\nunsafe")["passed"])
        self.assertFalse(runner.grade(case, "// safe\n/* safe */")["passed"])
        self.assertTrue(runner.grade(case, "const u = `keep // safe`;\nsafe")["passed"])
