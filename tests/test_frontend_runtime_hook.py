import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/personal-frontend/scripts/frontend_runtime_hook.py'
spec = importlib.util.spec_from_file_location('frontend_runtime_hook', SCRIPT)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class RuntimeHookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = patch.object(hook, 'STATE_DIR', self.root/'state')
        self.state.start()
        self.addCleanup(self.state.stop)

    def run_prompt(self, prompt, *, personal=True, session='session', event='UserPromptSubmit'):
        payload = dict(prompt=prompt, cwd=str(self.root), session_id=session, hook_event_name=event)
        output = io.StringIO()
        with patch.object(hook, 'looks_like_personal_workspace', return_value=personal), patch.object(hook.sys, 'stdin', io.StringIO(json.dumps(payload))), contextlib.redirect_stdout(output):
            self.assertEqual(hook.main(), 0)
        return json.loads(output.getvalue()) if output.getvalue() else None

    def test_ui_prompts(self):
        for prompt in ['调整网页布局和按钮', 'redesign the navbar', 'update theme colors', 'fix React layout']:
            with self.subTest(prompt=prompt): self.assertIsNotNone(self.run_prompt(prompt))

    def test_personal_ui_guard_and_context_budget(self):
        event = self.run_prompt('帮我做一个个人阅读器页面', session='')
        ctx = event['hookSpecificOutput']['additionalContext']
        self.assertLess(len(ctx), 600)
        self.assertIn('抽象漫画分镜造型', ctx)
        self.assertIn('拒绝呆板方正条条框框', ctx)
        self.assertIn('不锁死明黄撞色', ctx)
        self.assertIn('按用途选择明暗、布局、排版、密度和配色', ctx)
        self.assertIn('明确指定黑红 Neon 或延续既有 Neon 项目', ctx)
        self.assertIn('禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光', ctx)
        for phrase in ('局部修复不换肤', '跟随项目底色', '覆盖→交换→揭示',
                       'primary、secondary、ghost、danger、icon', 'CARD_HOVER', '320–430px'):
            self.assertIn(phrase, ctx)

    def test_backend_only_excluded(self):
        for prompt in ['修复数据库迁移', 'fix API auth middleware', '重构后端组件']:
            with self.subTest(prompt=prompt): self.assertIsNone(self.run_prompt(prompt))

    def test_nonpersonal_ui_not_automatic(self):
        self.assertIsNone(self.run_prompt('update navbar', personal=False))

    def test_explicit_invocation_outside_personal(self):
        for prompt in ['$personal-frontend', 'use personal-frontend', '使用 $personal-frontend']:
            with self.subTest(prompt=prompt): self.assertIsNotNone(self.run_prompt(prompt, personal=False))

    def test_explicit_disabled(self):
        for prompt in ['不要 $personal-frontend', "don't use personal-frontend", 'do not use $personal-frontend']:
            with self.subTest(prompt=prompt): self.assertIsNone(self.run_prompt(prompt, personal=False))

    def test_disabled_ui_does_not_rearm(self):
        self.assertIsNone(self.run_prompt('不要使用 personal-frontend，调整网页按钮'))

    def test_backend_with_real_ui_still_triggers(self):
        self.assertIsNotNone(self.run_prompt('修复 API 错误在页面上的反馈'))

    def test_weak_component_needs_frontend_project(self):
        self.assertIsNone(self.run_prompt('修改组件'))
        (self.root/'package.json').write_text('{"dependencies":{"react":"*"}}', encoding='utf-8')
        self.assertIsNotNone(self.run_prompt('修改组件'))

    def test_follow_up_after_ui(self):
        self.assertIsNotNone(self.run_prompt('调整按钮'))
        self.assertIsNotNone(self.run_prompt('继续优化'))
        self.assertIsNone(self.run_prompt('继续修复数据库'))

    def test_state_project_and_expiration(self):
        hook.arm('s', str(self.root))
        self.assertTrue(hook.read_armed('s', str(self.root)))
        self.assertFalse(hook.read_armed('s', str(self.root/'other')))
        with patch.object(hook.time, 'time', return_value=hook.time.time()+hook.ARM_TTL_SECONDS+1):
            self.assertFalse(hook.read_armed('s', str(self.root)))

    def test_invalid_state_and_project_json(self):
        hook.STATE_DIR.mkdir()
        hook.state_file('s').write_text('[]', encoding='utf-8')
        self.assertFalse(hook.read_armed('s', str(self.root)))
        for value in ['[]', '{', '{"dependencies":[]}']:
            (self.root/'package.json').write_text(value, encoding='utf-8')
            self.assertFalse(hook.looks_like_frontend_project(str(self.root)))

    def test_wrong_event_and_malformed_input(self):
        self.assertIsNone(self.run_prompt('$personal-frontend', event='Stop'))
        for value in ['{', '[]']:
            with patch.object(hook.sys, 'stdin', io.StringIO(value)), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(hook.main(), 0)
                self.assertEqual(out.getvalue(), '')

    def test_explicit_boundary(self):
        self.assertFalse(hook.EXPLICIT_SKILL.search('path/$personal-frontend'))
        self.assertFalse(hook.EXPLICIT_SKILL.search('x$personal-frontend'))

    def test_event_prompt_aliases(self):
        self.assertEqual(hook.event_prompt({'user_prompt':'hello'}), 'hello')
        self.assertEqual(hook.event_prompt({'message':'hello'}), 'hello')
        self.assertEqual(hook.event_prompt({'prompt':42}), '')

if __name__ == '__main__':
    unittest.main()
