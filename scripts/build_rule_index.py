"""Validate frontend-core's fixed Markdown schema and build its UTF-8 index."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
import re
import sys

IMPACT_ORDER = ('CRITICAL', 'HIGH', 'MEDIUM-HIGH', 'MEDIUM', 'LOW-MEDIUM', 'LOW')
CATEGORY_LABELS = {
    'react-performance': 'React 性能',
    'nextjs-performance': 'Next.js 与 RSC 性能',
    'component-composition': '组件组合架构',
    'rendering-performance': '渲染与长列表性能',
    'web-interface': 'Web 界面工程细节',
    'desktop-mobile-runtime': 'Electron 与 Capacitor 宿主运行',
    'native-dom': '原生 JS 与 DOM 控制台',
}
RULES_PATH = Path('skills/frontend-core/rules')
SCALARS = ('id', 'title', 'category', 'impact', 'impactDescription')
LISTS = ('appliesTo', 'tags', 'relatedReferences')
TARGETS = {'react', 'nextjs', 'typescript', 'css', 'html', 'electron', 'capacitor', 'vanilla-js'}
SECTIONS = ('规则说明', '反例（Incorrect）', '正例（Correct）', '验证与权衡')
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


@dataclass(frozen=True)
class RuleEntry:
    id: str
    title: str
    category: str
    impact: str
    description: str
    tags: tuple[str, ...]
    filename: str


def plain_text(value: str, field: str) -> str:
    """Reject YAML comments, nulls and nested values in the flat text schema."""
    value = value.strip()
    if (value.lower() in ('null', '~') or value.startswith(('#', '[', '{', '- ', '!'))
            or re.search(r'\s#|:(?:\s|$)', value) or value in ("''", '""')):
        raise ValueError(f'{field}: expected plain text, got {value!r}')
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    """Only flat key: value lines and two-space block lists are supported."""
    lines = text.split('\n')
    if lines[0] != '---' or '---' not in lines[1:]:
        raise ValueError('missing frontmatter delimiters ---')
    end = lines.index('---', 1)
    fields = {}
    items = None
    for number, line in enumerate(lines[1:end], 2):
        if not line.strip():
            continue
        if line.startswith('  - ') and items is not None:
            items.append(plain_text(line[4:], key))
            continue
        match = re.fullmatch(r'([a-zA-Z]+):(?: (.*))?', line)
        if not match:
            raise ValueError(f'line {number}: invalid frontmatter: {line}')
        key, value = match.groups()
        if key in fields or key not in SCALARS + LISTS:
            raise ValueError(f'line {number}: duplicate or unknown field {key}')
        items = None
        if key in LISTS:
            if value:
                raise ValueError(f'{key} requires a block list')
            items = []
            fields[key] = items
        else:
            fields[key] = plain_text(value or '', key)
    return fields, '\n'.join(lines[end + 1:])


def check_body(body: str, title: str) -> list[str]:
    # Do not count headings embedded in examples or let a fence span sections.
    headings, sections, examples = [], {}, set()
    current = None
    block = None
    errors = []
    for line in body.split('\n'):
        if block is not None:
            if line.rstrip() == '```':
                if any(s.strip() for s in block):
                    examples.add(current)
                block = None
            else:
                block.append(line)
        elif line.startswith('```'):
            if line[3:].strip() not in ('ts', 'tsx', 'css', 'js', 'html'):
                errors.append(f'{current}: unsupported code language: {line}')
            block = []
        elif line.startswith('# '):
            headings.append(line[2:].strip())
        elif line.startswith('## '):
            current = line[3:].strip()
            if current in sections:
                errors.append(f'duplicate heading: {current}')
            sections[current] = []
        elif current and line.strip():
            sections[current].append(line)
    if block is not None:
        errors.append('unclosed code fence')
    if headings != [title]:
        errors.append('H1 must match title')
    if tuple(sections) != SECTIONS:
        errors.append('expected sections in order: ' + ', '.join(SECTIONS))
    for name in SECTIONS[1:3]:
        if name not in examples:
            errors.append(f'{name}: missing non-empty fenced code block')
    if not sections.get(SECTIONS[0]):
        errors.append('missing 规则说明 text')
    checks = '\n'.join(sections.get(SECTIONS[-1], []))
    for label in ('如何验证', '适用权衡'):
        if not re.search(rf'^- \*\*{label}\*\*：[^\S\n]*\S', checks, re.M):
            errors.append(f'验证与权衡: missing {label}')
    return errors


def validate_rule_file(rule_path: Path, repo_root: Path) -> tuple[RuleEntry | None, list[str]]:
    errors = []
    try:
        root = repo_root.resolve()
        rule_path.resolve().relative_to(root)
        text = rule_path.read_bytes().decode('utf-8')
        if text.startswith('\ufeff') or '\r' in text:
            raise ValueError('expected UTF-8 without BOM and LF line endings')
        data, body = parse_frontmatter(text)
    except (OSError, ValueError, RuntimeError) as exc:
        return None, [f'{rule_path}: {exc}']

    for key in SCALARS + LISTS:
        if not data.get(key) or (key in LISTS and not all(data[key])):
            errors.append(f'missing or empty field: {key}')
    if not SLUG.fullmatch(data.get('id', '')):
        errors.append('id must be kebab-case')
    if not SLUG.fullmatch(rule_path.stem):
        errors.append('filename must be kebab-case')
    category = data.get('category')
    if category not in CATEGORY_LABELS or category != rule_path.parent.name:
        errors.append(f'invalid category or folder mismatch: {category}')
    if data.get('impact') not in IMPACT_ORDER:
        errors.append(f'invalid impact: {data.get("impact")}')
    for target in data.get('appliesTo', []):
        if target not in TARGETS:
            errors.append(f'unknown appliesTo: {target}')
    for ref in data.get('relatedReferences', []):
        try:
            # Recognize Windows absolute paths even on Linux runners.
            if PureWindowsPath(ref).anchor or '\\' in ref:
                raise ValueError('expected a relative path with forward slashes')
            target = (rule_path.parent / ref).resolve()
            target.relative_to(root)
            if not target.is_file():
                raise ValueError('file not found')
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f'relatedReferences: {ref}: {exc}')
    errors.extend(check_body(body, data.get('title', '')))
    if errors:
        return None, [f'{rule_path}: {error}' for error in errors]
    return RuleEntry(data['id'], data['title'], category, data['impact'],
                     data['impactDescription'], tuple(data['tags']), rule_path.name), []


def collect_rules(rules_dir: Path, repo_root: Path) -> tuple[list[RuleEntry], list[str]]:
    entries, errors, seen = [], [], {}
    for path in sorted(rules_dir.rglob('*'), key=lambda p: p.as_posix()):
        if path.suffix.lower() != '.md':
            continue
        if path.parent == rules_dir and path.name == 'INDEX.md':
            continue
        if path.suffix != '.md' or path.parent.parent != rules_dir:
            errors.append(f'{path}: expected category/rule.md')
            continue
        entry, issues = validate_rule_file(path, repo_root)
        errors.extend(issues)
        if entry is not None:
            if entry.id in seen:
                errors.append(f'{path}: duplicate id {entry.id}, first in {seen[entry.id]}')
            else:
                seen[entry.id] = path
                entries.append(entry)
    if not entries and not errors:
        errors.append(f'{rules_dir}: no rules found')
    return entries, errors


def render_index(rules: list[RuleEntry]) -> str:
    def escape(value):
        return value.replace('|', r'\|').replace('[', r'\[').replace(']', r'\]')

    def link(rule):
        return f'[{escape(rule.title)}]({rule.category}/{rule.filename})'

    ordered = sorted(rules, key=lambda r: (IMPACT_ORDER.index(r.impact),
                                           list(CATEGORY_LABELS).index(r.category), r.filename))
    lines = [
        '<!-- 由 scripts/build_rule_index.py --write 自动生成，请勿手工编辑。 -->',
        '# 前端专项规则索引', '',
        '先按症状和技术栈筛选，再按影响顺序打开相关的 1–3 条。用真实测量检验预期收益。', '',
        '## 总览统计', '',
        f'共 {len(rules)} 条规则，覆盖 {len({r.category for r in rules})} 个类别。', '',
        '| 优先级 | 规则数 |', '| --- | ---: |',
    ]
    for impact in IMPACT_ORDER:
        lines.append(f'| {impact} | {sum(r.impact == impact for r in rules)} |')
    lines.extend(['', '## 按优先级速查（CRITICAL → LOW）', '',
                  '| 优先级 | 规则 | 类别 | 标签 | 预期收益 |', '| --- | --- | --- | --- | --- |'])
    for rule in ordered:
        tags = escape('、'.join(rule.tags))
        lines.append(f'| {rule.impact} | {link(rule)} | {CATEGORY_LABELS[rule.category]} | '
                     f'{tags} | {escape(rule.description)} |')
    lines.extend(['', '## 按类别浏览'])
    for category, label in CATEGORY_LABELS.items():
        group = [r for r in ordered if r.category == category]
        if group:
            lines.extend(['', f'### {label}', ''])
            lines.extend(f'- `{r.impact}` {link(r)}' for r in group)
    return '\n'.join(lines) + '\n'


def write_index(index: Path, content: bytes) -> None:
    # Replace the directory entry only after a successful close, even if the
    # previous index shares an inode with another file.
    with TemporaryDirectory(dir=index.parent, prefix='.INDEX-') as staging:
        temporary = Path(staging) / index.name
        temporary.write_bytes(content)
        temporary.replace(index)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[1])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate INDEX.md')
    mode.add_argument('--check', action='store_true', help='verify INDEX.md (default)')
    args = parser.parse_args(argv)
    root = args.repo_root.resolve()
    directory = root / RULES_PATH
    index = directory / 'INDEX.md'
    try:
        if index.is_symlink() or directory.resolve() != directory:
            raise ValueError('rule directory and index must not redirect to another path')
        index.resolve().relative_to(root)
        entries, errors = collect_rules(directory, root)
        if errors:
            for message in errors:
                print(message, file=sys.stderr)
            return 1
        expected = render_index(entries).encode('utf-8')
        if args.write:
            write_index(index, expected)
        elif not index.is_file() or index.read_bytes() != expected:
            print(f'{index}: missing or stale. Run scripts/build_rule_index.py --write',
                  file=sys.stderr)
            return 1
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'{index}: {exc}', file=sys.stderr)
        return 1
    action = 'wrote' if args.write else 'verified'
    print(f'{action} INDEX.md: {len(entries)} rules, {len({r.category for r in entries})} categories')
    return 0


if __name__ == '__main__':
    sys.exit(main())
