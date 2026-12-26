"""Exercise the rule compiler without modifying the working tree."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / 'scripts'))
import build_rule_index as build


SAMPLE = """---
id: first
title: 同步显示名称
category: react-performance
impact: MEDIUM
impactDescription: 消除重复提交
appliesTo:
  - react
tags:
  - state
  - render
relatedReferences:
  - ../../references/state.md
---

# 同步显示名称

## 规则说明

名称由输入确定。渲染时直接读取它。

## 反例（Incorrect）

```tsx
useEffect(() => setName(person.name), [person])
```

## 正例（Correct）

```tsx
const name = person.name
```

## 验证与权衡

- **如何验证**：比较提交次数。
- **适用权衡**：可编辑草稿独立管理。
"""


class RuleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / '测试 project'
        self.rules = self.root / build.RULES_PATH
        self.index = self.rules / 'INDEX.md'
        self.first = self.rules / 'react-performance/first.md'
        self.first.parent.mkdir(parents=True)
        reference = self.rules.parent / 'references/state.md'
        reference.parent.mkdir()
        reference.write_bytes(b'# State\n')
        self.args = ['--repo-root', str(self.root)]

    def put(self, text=SAMPLE):
        self.first.write_bytes(text.encode('utf-8'))

    def rejected(self, text, reason):
        self.put(text)
        rule, errors = build.validate_rule_file(self.first, self.root)
        self.assertIsNone(rule)
        self.assertIn(reason, '\n'.join(errors))

    def test_live_repo_rules_and_index_in_sync(self):
        self.assertEqual(build.main(['--repo-root', str(REPO_ROOT), '--check']), 0)
        entries, errors = build.collect_rules(REPO_ROOT / build.RULES_PATH, REPO_ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(len(entries), 28)
        high = {rule.filename for rule in entries if rule.impact == 'HIGH'}
        self.assertTrue({'render-batch-geometry-observer.md',
                         'ui-shaped-focus-and-safe-box.md'}.issubset(high))
        self.assertEqual({r.category for r in entries}, set(build.CATEGORY_LABELS))
        self.assertEqual(len(build.CATEGORY_LABELS), 7)
        self.assertEqual({r.impact for r in entries}, set(build.IMPACT_ORDER))

    def test_valid_rule_and_deterministic_write_check(self):
        self.put()
        for slug, impact in [('third', 'CRITICAL'), ('second', 'CRITICAL')]:
            self.first.with_name(slug + '.md').write_bytes(
                SAMPLE.replace('first', slug).replace('MEDIUM', impact).encode('utf-8'))
        self.assertEqual(build.main(self.args + ['--write']), 0)
        self.assertEqual(build.main(self.args + ['--check']), 0)
        expected = self.index.read_bytes()
        self.assertNotIn(b'\r', expected)
        self.assertFalse(expected.startswith(b'\xef\xbb\xbf'))
        entries, errors = build.collect_rules(self.rules, self.root)
        self.assertFalse(errors)
        self.assertEqual(expected, build.render_index(entries[::-1]).encode('utf-8'))
        for section in expected.decode().split('## 按类别浏览'):
            self.assertLess(section.index('second.md'), section.index('third.md'))
            self.assertLess(section.index('third.md'), section.index('first.md'))
        for changed in (expected.replace(b'state', b'State', 1), expected.replace(b'\n', b'\r\n')):
            self.index.write_bytes(changed)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(build.main(self.args + ['--check']), 1)
            self.assertEqual(self.index.read_bytes(), changed)

    def test_missing_required_frontmatter_rejected(self):
        for key, fragment in [('impact', 'impact: MEDIUM\n'),
                              ('tags', 'tags:\n  - state\n  - render\n'),
                              ('relatedReferences', 'relatedReferences:\n  - ../../references/state.md\n')]:
            with self.subTest(key=key):
                self.rejected(SAMPLE.replace(fragment, ''), key)

    def test_yaml_empty_or_structured_values_are_not_text(self):
        for value in ['# missing', 'null', '~', '[]', '{}', 'key: value', '""']:
            with self.subTest(value=value):
                self.rejected(SAMPLE.replace('  - state', '  - ' + value), 'tags')
                self.rejected(SAMPLE.replace('消除重复提交', value), 'impactDescription')

    def test_failed_replace_preserves_previous_index_and_cleans_staging(self):
        self.put()
        self.index.write_bytes(b'previous')
        with patch.object(Path, 'replace', side_effect=PermissionError('locked')):
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(build.main(self.args + ['--write']), 1)
            self.assertIn('locked', errors.getvalue())
        self.assertEqual(self.index.read_bytes(), b'previous')
        self.assertEqual(list(self.rules.glob('.INDEX-*')), [])

    def test_write_does_not_modify_another_hard_link(self):
        self.put()
        other = self.root / 'independent.md'
        other.write_bytes(b'keep')
        try:
            os.link(other, self.index)
        except OSError as error:
            self.skipTest(f'hard links unavailable: {error}')
        self.assertEqual(build.main(self.args + ['--write']), 0)
        self.assertEqual(other.read_bytes(), b'keep')
        self.assertNotEqual(self.index.read_bytes(), b'keep')

    def test_invalid_impact_and_category_mismatch_rejected(self):
        self.rejected(SAMPLE.replace('MEDIUM', 'URGENT'), 'impact')
        self.rejected(SAMPLE.replace('react-performance', 'native-dom'), 'category')
        self.rejected(SAMPLE.replace('  - react', '  - unknown'), 'appliesTo')

    def test_duplicate_rule_id_rejected(self):
        self.put()
        other = self.rules / 'native-dom/another.md'
        other.parent.mkdir()
        other.write_bytes(SAMPLE.replace('react-performance', 'native-dom').encode())
        _, errors = build.collect_rules(self.rules, self.root)
        self.assertIn('duplicate id first', '\n'.join(errors))
        self.index.write_bytes(b'previous')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build.main(self.args + ['--write']), 1)
        self.assertEqual(self.index.read_bytes(), b'previous')

    def test_missing_code_blocks_or_sections_rejected(self):
        self.rejected(SAMPLE.replace('## 反例（Incorrect）', ''), 'Incorrect')
        self.rejected(SAMPLE.replace('const name = person.name', '   '), 'Correct')
        self.rejected(SAMPLE.replace('```tsx\nconst name = person.name\n```', ''), 'Correct')
        self.rejected(SAMPLE.replace('## 规则说明', ''), '规则说明')
        self.rejected(SAMPLE.replace('## 验证与权衡', ''), '验证与权衡')

    def test_broken_or_escaping_related_reference_rejected(self):
        (self.root.parent / 'outside.md').write_bytes(b'outside')
        for path in ['../../references/gone.md', '../../../outside.md',
                     '../../../../../outside.md', '../../references',
                     (self.rules.parent / 'references/state.md').as_posix(), 'C:/outside.md']:
            with self.subTest(path=path):
                self.rejected(SAMPLE.replace('../../references/state.md', path), 'relatedReferences')

    def test_invalid_encoding_fields_and_title_rejected(self):
        self.rejected('\ufeff' + SAMPLE, 'BOM')
        self.rejected(SAMPLE.replace('\n', '\r\n'), 'LF')
        self.rejected(SAMPLE.replace('id: first', 'id: not_Slug'), 'id')
        self.rejected(SAMPLE.replace('id: first', 'id: first\nid: second'), 'duplicate')
        self.rejected(SAMPLE.replace('# 同步显示名称', '# 错误'), 'title')
        self.rejected(SAMPLE.replace('  - state', ' - state'), 'frontmatter')

    def test_cli_default_read_only_and_mutually_exclusive_modes(self):
        self.put()
        def cli(*options):
            return subprocess.run([sys.executable, '-B', str(Path(build.__file__)),
                                   *self.args, *options], capture_output=True)
        self.assertEqual(cli().returncode, 1)
        self.assertEqual(cli('--check', '--write').returncode, 2)
        self.assertEqual(cli('--w').returncode, 2)
        self.assertFalse(self.index.exists())
        self.assertEqual(cli('--write').returncode, 0)
        self.assertEqual(cli().returncode, 0)
        self.index.write_bytes(b'changed')
        self.assertEqual(cli('--check').returncode, 1)
        self.assertEqual(self.index.read_bytes(), b'changed')


SHELL = shutil.which('pwsh') or shutil.which('powershell')


@unittest.skipUnless(SHELL, 'PowerShell is required for validate.ps1 integration')
class ValidatorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / '测试 project'
        shutil.copytree(REPO_ROOT / 'skills', self.root / 'skills')
        for name in ('LICENSE', 'README.md', 'skills.json'):
            shutil.copyfile(REPO_ROOT / name, self.root / name)
        # An alternate data root must not supply the executable checker.
        (self.root / 'scripts').mkdir()
        (self.root / 'scripts/build_rule_index.py').write_bytes(b'raise SystemExit(42)')
        self.readme = self.root / 'README.md'

    def validate(self, expected):
        command = [SHELL, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                   str(REPO_ROOT / 'scripts/validate.ps1'), '-RepoRoot', str(self.root)]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding='utf-8', timeout=60)
        self.assertEqual(result.returncode, expected, result.stdout)
        return result.stdout

    def test_visible_readme_versions_and_alternate_root(self):
        self.assertIn('Zyntax validation passed.', self.validate(0))
        original = self.readme.read_text(encoding='utf-8')
        row = next(line for line in original.splitlines() if line.startswith('| [`frontend-core`]'))
        version = row.split('|')[-2].strip()
        for replacement in ('', row.replace(version, '`0.0.0`'),
                            row.replace(version, '`0.0.0` | ' + version),
                            '```md\n' + row + '\n```'):
            with self.subTest(row=replacement):
                self.readme.write_bytes(original.replace(row, replacement).encode())
                self.assertIn('frontend-core:', self.validate(1))

    def test_multiple_failures_keep_independent_diagnostics(self):
        (self.root / 'LICENSE').unlink()
        (self.root / 'skills/personal-frontend/SKILL.md').unlink()
        (self.root / 'skills/personal-frontend/agents/openai.yaml').unlink()
        rule = self.root / build.RULES_PATH / 'native-dom/dom-delegation-and-cleanup.md'
        rule.write_bytes(rule.read_bytes().replace('## 规则说明'.encode(), b''))
        output = self.validate(1)
        for message in ('Root LICENSE is missing', 'personal-frontend: SKILL.md is missing',
                        'personal-frontend: agents/openai.yaml is missing',
                        'Rule index check failed', '测试 project', '规则说明'):
            self.assertIn(message, output)


if __name__ == '__main__':
    unittest.main()
