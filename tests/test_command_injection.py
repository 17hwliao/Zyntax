import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


build_cmd = _load('build_commands', 'scripts/build_commands.py')
hook = _load('zyntax_runtime_hook', 'scripts/zyntax_runtime_hook.py')


class CommandBuilderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'skills/frontend-core').mkdir(parents=True)
        (self.root / 'skills/personal-frontend').mkdir(parents=True)
        (self.root / 'skills/frontend-core/SKILL.md').write_bytes(b'# core\n')
        (self.root / 'skills/personal-frontend/SKILL.md').write_bytes(b'# visual\n')
        (self.root / 'skills.json').write_bytes(json.dumps({
            'name': 'Zyntax',
            'schemaVersion': 1,
            'skills': [
                {'name': 'frontend-core', 'path': 'skills/frontend-core', 'version': '1.1.0', 'license': 'Apache-2.0'},
                {'name': 'personal-frontend', 'path': 'skills/personal-frontend', 'version': '2.1.1', 'license': 'Apache-2.0'},
            ],
        }).encode('utf-8'))
        (self.root / 'commands').mkdir()

    def write_scenes(self, payload: dict) -> Path:
        path = self.root / 'commands/scenes.json'
        path.write_bytes((json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
        return path

    def sample_payload(self) -> dict:
        return {
            'schemaVersion': 1,
            'prefix': '/',
            'scenes': [
                {
                    'name': 'fe-core',
                    'title': '纯工程核心',
                    'description': '只加载工程核心',
                    'argumentHint': '<需求>',
                    'skills': ['frontend-core'],
                    'armPersonalVisual': False,
                    'suppressPersonalVisual': True,
                    'readFiles': ['skills/frontend-core/SKILL.md'],
                    'gates': ['不套用个人视觉。'],
                },
                {
                    'name': 'fe-app',
                    'title': '个人应用双开',
                    'description': '同时加载工程与个人视觉',
                    'argumentHint': '<页面>',
                    'skills': ['frontend-core', 'personal-frontend'],
                    'armPersonalVisual': True,
                    'suppressPersonalVisual': False,
                    'readFiles': ['skills/frontend-core/SKILL.md', 'skills/personal-frontend/SKILL.md'],
                    'gates': ['落齐像素切屏与五类按钮。'],
                },
            ],
        }

    def test_live_repo_commands_in_sync(self):
        scenes, errors = build_cmd.load_and_validate_scenes(REPO_ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(len(scenes), 7)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build_cmd.main(['--repo-root', str(REPO_ROOT), '--check']), 0)

    def test_write_check_and_orphan_detection(self):
        self.write_scenes(self.sample_payload())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build_cmd.main(['--repo-root', str(self.root)]), 1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build_cmd.main(['--repo-root', str(self.root), '--write']), 0)
            self.assertEqual(build_cmd.main(['--repo-root', str(self.root), '--check']), 0)

        orphan = self.root / 'commands/prompts/fe-stale.md'
        orphan.write_bytes(b'stale\n')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build_cmd.main(['--repo-root', str(self.root), '--check']), 1)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build_cmd.main(['--repo-root', str(self.root), '--write']), 0)
        self.assertFalse(orphan.exists())

    def test_schema_rejects_invalid_scenes(self):
        cases = [
            ('bad-slug', lambda p: p['scenes'][0].update(name='bad-name'), 'fe-<kebab-case>'),
            ('dup-name', lambda p: p['scenes'][1].update(name='fe-core'), 'duplicate'),
            ('conflict-flags', lambda p: p['scenes'][0].update(armPersonalVisual=True, suppressPersonalVisual=True), 'cannot both be true'),
            ('unknown-skill', lambda p: p['scenes'][0].update(skills=['nonexistent']), 'unknown skill'),
            ('missing-file', lambda p: p['scenes'][0].update(readFiles=['skills/frontend-core/missing.md']), 'not found'),
            ('escape-path', lambda p: p['scenes'][0].update(readFiles=['skills/../../outside.md']), 'outside'),
        ]
        for label, mutate, expected in cases:
            with self.subTest(case=label):
                payload = self.sample_payload()
                mutate(payload)
                self.write_scenes(payload)
                _, errors = build_cmd.load_and_validate_scenes(self.root)
                self.assertTrue(errors, f'expected validation error for {label}')
                if label != 'escape-path':
                    self.assertIn(expected, '\n'.join(errors))


class RuntimeCommandHookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.host_root = self.root / 'host-codex'
        self.state_dir = self.root / 'state'
        self.scenes_path = REPO_ROOT / 'commands/scenes.json'

    def run_hook(self, prompt: str, *, cwd: str | None = None, session: str = 's1',
                 event: str = 'UserPromptSubmit', enable_fallback: bool = True):
        payload = {
            'prompt': prompt,
            'cwd': cwd or str(self.root),
            'session_id': session,
            'hook_event_name': event,
        }
        return hook.handle_event(
            payload,
            host_root=self.host_root,
            scenes_path=self.scenes_path,
            state_dir=self.state_dir,
            enable_fallback=enable_fallback,
        )

    def test_single_scene_commands_inject_exact_context(self):
        res_perf = self.run_hook('/fe-perf 首屏加载太慢了')
        self.assertIsNotNone(res_perf)
        ctx = res_perf['hookSpecificOutput']['additionalContext']
        self.assertIn('/fe-perf', ctx)
        self.assertIn('skills/frontend-core/references/performance.md', ctx)
        self.assertIn('显式禁用 personal-frontend', ctx)
        self.assertNotIn('skills/personal-frontend/', ctx)
        self.assertFalse(self.state_dir.exists())

        res_app = self.run_hook('/fe-app 新建个人仪表盘')
        self.assertIsNotNone(res_app)
        app_ctx = res_app['hookSpecificOutput']['additionalContext']
        self.assertIn('/fe-app', app_ctx)
        self.assertIn('skills/personal-frontend/SKILL.md', app_ctx)
        self.assertIn('启用 personal-frontend 强制视觉交付门禁', app_ctx)
        self.assertTrue(self.state_dir.exists())

    def test_visual_direction_is_separate_from_interaction_requirements(self):
        for name, task in [('fe-app', '设计长文阅读器'), ('fe-ui', '调整核对表格密度')]:
            with self.subTest(name=name):
                prompt = (REPO_ROOT / f'commands/prompts/{name}.md').read_text(encoding='utf-8')
                result = self.run_hook(f'/{name} {task}')
                for context in (prompt, result['hookSpecificOutput']['additionalContext']):
                    self.assertIn('抽象漫画分镜造型', context)
                    self.assertIn('拒绝呆板方正条条框框', context)
                    self.assertIn('不锁死明黄撞色', context)
                    self.assertIn('按用途选择明暗、布局、排版、密度和配色', context)
                    self.assertIn('明确指定黑红 Neon 或延续既有 Neon 项目', context)
                    self.assertIn('禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光', context)
                    self.assertIn('局部修复不换肤', context)
                    self.assertIn('跟随项目底色', context)
                    self.assertNotIn('强制视觉交付门禁（黑红', context)
                    for phrase in ('references/layouts.md', '覆盖→交换→揭示',
                                   'primary/secondary/ghost/danger/icon', 'CARD_HOVER'):
                        self.assertIn(phrase, context)

    def test_engineering_commands_do_not_prescribe_a_theme(self):
        for name in ('fe-core', 'fe-arch', 'fe-async', 'fe-dom', 'fe-perf'):
            with self.subTest(name=name):
                prompt = (REPO_ROOT / f'commands/prompts/{name}.md').read_text(encoding='utf-8')
                self.assertIn('显式禁用 `personal-frontend` 个人视觉覆盖', prompt)
                self.assertNotIn('禁止默认使用黑底红字', prompt)

    def test_suppressed_visual_does_not_leak_personal_gates(self):
        for prompt in ('/fe-core /fe-app 客户项目', '/fe-ui 不使用 personal-frontend'):
            with self.subTest(prompt=prompt):
                context = self.run_hook(prompt)['hookSpecificOutput']['additionalContext']
                self.assertIn('显式禁用 personal-frontend', context)
                self.assertNotIn('CARD_HOVER', context)
                self.assertNotIn('像素网格遮罩切屏', context)
                self.assertNotIn('禁止默认使用黑底红字', context)

    def test_combined_commands_dedup_and_visual_precedence(self):
        # /fe-app + /fe-perf -> visual armed + perf rules included
        res = self.run_hook('/fe-app /fe-perf 个人播放器优化')
        ctx = res['hookSpecificOutput']['additionalContext']
        self.assertIn('/fe-app /fe-perf', ctx)
        self.assertIn('启用 personal-frontend 强制视觉交付门禁', ctx)
        self.assertIn('skills/frontend-core/references/performance.md', ctx)
        self.assertEqual(ctx.count('skills/frontend-core/SKILL.md'), 1)

        # /fe-core + /fe-app -> /fe-core wins and suppresses personal visual
        res_sup = self.run_hook('/fe-core /fe-app 客户项目重构')
        sup_ctx = res_sup['hookSpecificOutput']['additionalContext']
        self.assertIn('显式禁用 personal-frontend', sup_ctx)
        self.assertNotIn('skills/personal-frontend/', sup_ctx)

    def test_ignores_paths_urls_negations_and_unknown_commands(self):
        for prompt in [
            '查看 https://example.com/fe-perf 日志',
            '编辑 src/fe-ui/index.ts 文件',
            '不要 /fe-ui 修复按钮',
            '/fe-unknown 做点事',
        ]:
            with self.subTest(prompt=prompt):
                self.assertIsNone(self.run_hook(prompt, enable_fallback=False))
        self.assertIsNone(self.run_hook('/fe-perf', event='Stop'))

    def test_fe_core_suppresses_even_in_personal_workspace(self):
        personal_cwd = str(self.root / 'Documents' / 'ChatGPT' / 'my-app')
        res = self.run_hook('/fe-core 调整网页布局和按钮', cwd=personal_cwd)
        self.assertIsNotNone(res)
        ctx = res['hookSpecificOutput']['additionalContext']
        self.assertIn('显式禁用 personal-frontend', ctx)
        self.assertNotIn('skills/personal-frontend/', ctx)

    def test_fe_core_disarms_previous_personal_visual_session(self):
        personal_cwd = str(self.root / 'Documents' / 'ChatGPT' / 'my-app')
        # Turn 1: /fe-app arms personal visual
        self.assertIsNotNone(self.run_hook('/fe-app 新建首页', cwd=personal_cwd, session='s-disarm'))
        # Turn 2: /fe-core suppresses AND disarms session state
        res_core = self.run_hook('/fe-core 改为客户主题', cwd=personal_cwd, session='s-disarm')
        self.assertIn('显式禁用 personal-frontend', res_core['hookSpecificOutput']['additionalContext'])
        # Turn 3: generic follow-up must NOT resurrect personal visual gate
        self.assertIsNone(self.run_hook('继续优化一下', cwd=personal_cwd, session='s-disarm', enable_fallback=True))

    def test_fallback_preserves_personal_frontend_heuristic(self):
        personal_cwd = str(self.root / 'Documents' / 'ChatGPT' / 'my-app')
        res = self.run_hook('调整网页布局和按钮', cwd=personal_cwd, enable_fallback=True)
        self.assertIsNotNone(res)
        context = res['hookSpecificOutput']['additionalContext']
        self.assertIn('personal-frontend 运行时门禁', context)
        self.assertIn('禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光', context)
        self.assertIn('局部修复不换肤', context)
        self.assertIn('references/layouts.md', context)
        self.assertIsNone(self.run_hook('修复数据库迁移', cwd=personal_cwd, enable_fallback=True))


SHELL = shutil.which('pwsh') or shutil.which('powershell')


@unittest.skipUnless(SHELL, 'PowerShell is required for install.ps1 tests')
class CommandInstallerTests(unittest.TestCase):
    def test_install_commands_custom_host_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            host_root = Path(tmp).resolve() / 'custom-host'
            skills_root = host_root / 'my-custom-skills'
            base_cmd = [
                SHELL, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                str(REPO_ROOT / 'scripts/install.ps1'),
                '-Target', 'Custom', '-SkillsRoot', str(skills_root),
                '-Mode', 'Copy', '-InstallCommands',
            ]
            first = subprocess.run(base_cmd, capture_output=True, encoding='utf-8', errors='replace', timeout=60)
            self.assertEqual(first.returncode, 0, (first.stdout or '') + (first.stderr or ''))
            cmd_dir = host_root / 'commands'
            installed = sorted(p.name for p in cmd_dir.glob('fe-*.md'))
            self.assertEqual(len(installed), 7)
            fe_perf = (cmd_dir / 'fe-perf.md').read_text(encoding='utf-8')
            self.assertNotIn('~/.codex', fe_perf)
            self.assertIn(skills_root.as_posix() + '/frontend-core/SKILL.md', fe_perf)

            # Without -BackupExisting must refuse to overwrite
            second = subprocess.run(base_cmd, capture_output=True, encoding='utf-8', errors='replace', timeout=60)
            self.assertNotEqual(second.returncode, 0)

            # With -BackupExisting succeeds and creates backup
            third = subprocess.run(base_cmd + ['-BackupExisting'], capture_output=True, encoding='utf-8', errors='replace', timeout=60)
            self.assertEqual(third.returncode, 0, (third.stdout or '') + (third.stderr or ''))
            self.assertIn('Commands: installed 7, skipped 0.', third.stdout or '')


if __name__ == '__main__':
    unittest.main()
