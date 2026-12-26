"""Validate commands/scenes.json and generate deterministic slash-command prompts."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path, PureWindowsPath
import re
import sys
from tempfile import TemporaryDirectory

SCENES_FILE = Path('commands/scenes.json')
PROMPTS_DIR = Path('commands/prompts')
INDEX_FILE = Path('commands/INDEX.md')
MANIFEST_FILE = Path('skills.json')
COMMAND_SLUG = re.compile(r'fe-[a-z0-9]+(?:-[a-z0-9]+)*')


@dataclass(frozen=True)
class SceneSpec:
    name: str
    title: str
    description: str
    argument_hint: str
    skills: tuple[str, ...]
    arm_personal_visual: bool
    suppress_personal_visual: bool
    read_files: tuple[str, ...]
    gates: tuple[str, ...]


def _check_non_empty_str(obj: dict, key: str, label: str, errors: list[str]) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip() or '\n' in value or '\r' in value:
        errors.append(f'{label}: {key} must be a non-empty single-line string')
        return ''
    return value.strip()


def _check_str_list(obj: dict, key: str, label: str, errors: list[str]) -> tuple[str, ...]:
    value = obj.get(key)
    if not isinstance(value, list) or not value:
        errors.append(f'{label}: {key} must be a non-empty list of strings')
        return ()
    cleaned: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip() or '\n' in item or '\r' in item:
            errors.append(f'{label}: {key} contains an invalid entry')
            return ()
        cleaned.append(item.strip())
    return tuple(cleaned)


def load_declared_skills(repo_root: Path) -> set[str]:
    manifest_path = repo_root / MANIFEST_FILE
    data = json.loads(manifest_path.read_bytes().decode('utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('skills'), list):
        raise ValueError('skills.json must contain a skills list')
    return {
        str(entry['name']).strip()
        for entry in data['skills']
        if isinstance(entry, dict) and isinstance(entry.get('name'), str)
    }


def load_and_validate_scenes(repo_root: Path) -> tuple[list[SceneSpec], list[str]]:
    root = repo_root.resolve()
    scenes_path = root / SCENES_FILE
    errors: list[str] = []
    try:
        if scenes_path.is_symlink():
            raise ValueError('scenes.json must not be a symlink')
        scenes_path.resolve().relative_to(root)
        raw_bytes = scenes_path.read_bytes()
        text = raw_bytes.decode('utf-8')
        if text.startswith('\ufeff') or '\r' in text:
            raise ValueError('scenes.json must use UTF-8 without BOM and LF line endings')
        payload = json.loads(text)
    except (OSError, ValueError, RuntimeError) as exc:
        return [], [f'{scenes_path}: {exc}']

    if not isinstance(payload, dict):
        return [], [f'{scenes_path}: root must be a JSON object']
    if payload.get('schemaVersion') != 1:
        errors.append(f'{scenes_path}: schemaVersion must be 1')
    if payload.get('prefix') != '/':
        errors.append(f'{scenes_path}: prefix must be "/"')
    raw_scenes = payload.get('scenes')
    if not isinstance(raw_scenes, list) or not raw_scenes:
        errors.append(f'{scenes_path}: scenes must be a non-empty list')
        return [], errors

    try:
        declared_skills = load_declared_skills(root)
    except (OSError, ValueError) as exc:
        return [], [f'{root / MANIFEST_FILE}: {exc}']

    specs: list[SceneSpec] = []
    seen_names: set[str] = set()
    for idx, item in enumerate(raw_scenes):
        label = f'scenes[{idx}]'
        if not isinstance(item, dict):
            errors.append(f'{label}: entry must be an object')
            continue
        name = _check_non_empty_str(item, 'name', label, errors)
        if name:
            label = f'/{name}'
            if not COMMAND_SLUG.fullmatch(name):
                errors.append(f'{label}: command name must match fe-<kebab-case>')
            if name in seen_names:
                errors.append(f'{label}: duplicate scene command name')
            seen_names.add(name)

        title = _check_non_empty_str(item, 'title', label, errors)
        description = _check_non_empty_str(item, 'description', label, errors)
        argument_hint = _check_non_empty_str(item, 'argumentHint', label, errors)
        skills = _check_str_list(item, 'skills', label, errors)
        read_files = _check_str_list(item, 'readFiles', label, errors)
        gates = _check_str_list(item, 'gates', label, errors)

        arm_visual = item.get('armPersonalVisual')
        suppress_visual = item.get('suppressPersonalVisual')
        if not isinstance(arm_visual, bool) or not isinstance(suppress_visual, bool):
            errors.append(f'{label}: armPersonalVisual and suppressPersonalVisual must be booleans')
            arm_visual = False
            suppress_visual = False
        elif arm_visual and suppress_visual:
            errors.append(f'{label}: armPersonalVisual and suppressPersonalVisual cannot both be true')

        for skill_name in skills:
            if skill_name not in declared_skills:
                errors.append(f'{label}: unknown skill {skill_name!r}')
        if arm_visual and 'personal-frontend' not in skills:
            errors.append(f'{label}: armPersonalVisual=true requires personal-frontend in skills')

        seen_files: set[str] = set()
        for rel in read_files:
            if rel in seen_files:
                errors.append(f'{label}: duplicate readFiles entry {rel}')
                continue
            seen_files.add(rel)
            if PureWindowsPath(rel).anchor or '\\' in rel or not rel.startswith('skills/'):
                errors.append(f'{label}: readFiles entry must be a forward-slash path under skills/: {rel}')
                continue
            try:
                target = (root / rel).resolve()
                target.relative_to(root)
                if not target.is_file():
                    errors.append(f'{label}: readFiles target not found: {rel}')
            except (OSError, ValueError, RuntimeError) as exc:
                errors.append(f'{label}: readFiles invalid path {rel}: {exc}')

        if not errors:
            specs.append(SceneSpec(
                name=name,
                title=title,
                description=description,
                argument_hint=argument_hint,
                skills=skills,
                arm_personal_visual=arm_visual,
                suppress_personal_visual=suppress_visual,
                read_files=read_files,
                gates=gates,
            ))
    return (specs if not errors else []), errors


def _yaml_quote(value: str) -> str:
    escaped = value.replace('\\', '\\\\').replace('"', '\\"')
    return f'"{escaped}"'


def _to_host_skill_path(repo_rel_path: str) -> str:
    # Installers rewrite ~/.codex to the target host root (~/.claude, ~/.gemini/config, etc.).
    assert repo_rel_path.startswith('skills/')
    return '~/.codex/' + repo_rel_path


def render_prompt_markdown(scene: SceneSpec) -> str:
    visual_policy = (
        '先尊重用户指定风格和既有设计，局部修复不换肤。新建个人界面默认采用抽象漫画分镜造型（有指向尖尾与折来折去的不规则折面轮廓、网点折线背景、斜切控件，拒绝呆板方正条条框框，不用毛玻璃与辉光），再按用途选择明暗、布局、排版、密度和配色，不锁死明黄撞色。仅在明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格。其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。启用 `personal-frontend` 强制视觉交付门禁（多视图像素网格遮罩切屏跟随项目底色（覆盖→交换→揭示）、primary/secondary/ghost/danger/icon 五类按钮、默认 `CARD_HOVER` 轻触声、桌面与 320–430px 实际矩形验收）。'
        if scene.arm_personal_visual
        else '显式禁用 `personal-frontend` 个人视觉覆盖。沿用项目既有设计系统、tokens 与组件，局部修复不换肤。'
    )
    lines = [
        '---',
        f'name: {scene.name}',
        f'description: {_yaml_quote(scene.description)}',
        f'argument-hint: {_yaml_quote(scene.argument_hint)}',
        '---',
        '',
        '<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->',
        f'# /{scene.name} — {scene.title}',
        '',
        f'当前任务通过 `/{scene.name}` 激活 Zyntax 场景注入（涉及 Skill：{", ".join(f"`{s}`" for s in scene.skills)}）。',
        '',
        '## 必读上下文（按顺序读取）',
        '',
    ]
    for rel in scene.read_files:
        lines.append(f'- `{_to_host_skill_path(rel)}`')
    lines.extend([
        '',
        '## 视觉策略',
        '',
        f'- {visual_policy}',
        '',
        '## 场景交付门禁',
        '',
    ])
    for idx, gate in enumerate(scene.gates, 1):
        lines.append(f'{idx}. {gate}')
    lines.extend([
        '',
        '## 用户任务输入',
        '',
        '$ARGUMENTS',
        '',
    ])
    return '\n'.join(lines)


def render_commands_index(scenes: list[SceneSpec]) -> str:
    lines = [
        '<!-- 由 scripts/build_commands.py --write 自动生成，请勿手工编辑。 -->',
        '# Zyntax 分场景 `/` 命令注入索引',
        '',
        '根据当前任务场景输入对应 `/` 命令，仅注入该场景真正需要的 Skill、参考与专项规则，避免全量上下文膨胀或误触发个人视觉模板。',
        '',
        '## 场景命令总览',
        '',
        '| 命令 | 场景 | 注入 Skill | 视觉门禁 | 模板 |',
        '| --- | --- | --- | --- | --- |',
    ]
    for scene in scenes:
        skills_text = ' + '.join(f'`{s}`' for s in scene.skills)
        visual_badge = '按用途设计，保留交互门禁' if scene.arm_personal_visual else '禁用个人视觉覆盖'
        lines.append(
            f'| `/{scene.name}` | {scene.title} | {skills_text} | {visual_badge} | '
            f'[`prompts/{scene.name}.md`](prompts/{scene.name}.md) |'
        )
    lines.extend([
        '',
        '## 两条生效通道',
        '',
        '1. **原生 `/` 命令模板**（`commands/prompts/fe-*.md`）：通过 `python scripts/install.py --install-commands` 安装，使用 `--target` 指定宿主（Codex → `~/.codex/prompts/`、Claude Code → `~/.claude/commands/`、Antigravity → `~/.gemini/config/skills/fe-*/SKILL.md`）。',
        '2. **运行时 Hook 注入器**（`scripts/zyntax_runtime_hook.py`）：挂接 `UserPromptSubmit` 生命周期，拦截单个或多个组合命令（如 `/fe-perf /fe-async ...`），实时注入精确文件路径与视觉开关，并在无 `/` 命令时回退到 `personal-frontend` 既有自动门禁。',
        '',
        '## 维护',
        '',
        '修改 `commands/scenes.json` 后运行：',
        '',
        '```powershell',
        'python ./scripts/build_commands.py --write',
        'python ./scripts/build_commands.py --check',
        '```',
        '',
    ])
    return '\n'.join(lines)


def atomic_write_bytes(target: Path, content: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent, prefix='.CMD-') as staging:
        tmp = Path(staging) / target.name
        tmp.write_bytes(content)
        tmp.replace(target)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate slash command prompts and INDEX.md')
    mode.add_argument('--check', action='store_true', help='verify generated files match scenes.json (default)')
    args = parser.parse_args(argv)

    root = args.repo_root.resolve()
    commands_dir = root / 'commands'
    prompts_dir = root / PROMPTS_DIR
    index_path = root / INDEX_FILE

    try:
        if commands_dir.is_symlink() or (prompts_dir.exists() and prompts_dir.is_symlink()) or index_path.is_symlink():
            raise ValueError('commands directory and generated outputs must not be symlinks')
        scenes, errors = load_and_validate_scenes(root)
        if errors:
            for msg in errors:
                print(msg, file=sys.stderr)
            return 1

        expected_files: dict[Path, bytes] = {
            index_path: render_commands_index(scenes).encode('utf-8'),
        }
        expected_prompt_names: set[str] = set()
        for scene in scenes:
            filename = f'{scene.name}.md'
            expected_prompt_names.add(filename)
            expected_files[prompts_dir / filename] = render_prompt_markdown(scene).encode('utf-8')

        if args.write:
            prompts_dir.mkdir(parents=True, exist_ok=True)
            for existing in prompts_dir.glob('*.md'):
                if existing.name not in expected_prompt_names:
                    existing.unlink()
            for target, content in expected_files.items():
                atomic_write_bytes(target, content)
            print(f'wrote commands: {len(scenes)} scenes')
            return 0

        drift: list[str] = []
        if prompts_dir.is_dir():
            for existing in sorted(prompts_dir.glob('*.md')):
                if existing.name not in expected_prompt_names:
                    drift.append(f'{existing}: unexpected orphan prompt file')
        for target, content in expected_files.items():
            if not target.is_file() or target.is_symlink() or target.read_bytes() != content:
                drift.append(f'{target}: missing or stale. Run scripts/build_commands.py --write')
        if drift:
            for msg in drift:
                print(msg, file=sys.stderr)
            return 1
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'{commands_dir}: {exc}', file=sys.stderr)
        return 1

    print(f'verified commands: {len(scenes)} scenes')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
