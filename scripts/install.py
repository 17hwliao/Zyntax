#!/usr/bin/env python3
"""Install Zyntax skills and optional scene prompts using only the standard library."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys

HOSTS = {"codex": ".codex", "claude": ".claude", "antigravity": ".gemini/config"}
TEXT_TYPES = {".md", ".py", ".yaml", ".json"}


@dataclass(frozen=True)
class Item:
    source: Path
    dest: Path
    kind: str

    def backup_path(self, root):
        if self.kind in ("prompt", "command-skill"):
            root = root / "commands"
        return root / self.dest.name


def within(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def overlap(a, b):
    return within(a, b) or within(b, a)


def linked(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def safe_name(name):
    if (not isinstance(name, str) or not name or name != name.strip() or name.endswith(".")
            or re.search(r'[\\/\x00-\x1f<>:"|?*]', name) or PureWindowsPath(name).is_reserved()):
        raise ValueError(f"Expected one safe path segment: {name!r}")
    return name


def source_path(repo, rel):
    if (not isinstance(rel, str) or not rel or PureWindowsPath(rel).anchor
            or ".." in PureWindowsPath(rel).parts or Path(rel).is_absolute()):
        raise ValueError(f"Invalid repository path: {rel!r}")
    path = repo / rel
    if not within(path.resolve(strict=True), repo):
        raise ValueError(f"Source escapes repository: {path}")
    current = path
    while current != repo:
        if linked(current):
            raise ValueError(f"Linked source: {current}")
        current = current.parent
    return path


def plan(repo, skills, target, mode, commands):
    manifest = json.loads(source_path(repo, "skills.json").read_text(encoding="utf-8-sig"))
    entries = manifest.get("skills") if isinstance(manifest, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a non-empty skills array")
    if mode == "copy" and not source_path(repo, "LICENSE").is_file():
        raise ValueError("Missing root LICENSE")
    items = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Invalid skill entry")
        name = safe_name(entry.get("name"))
        source = source_path(repo, entry.get("path"))
        if not (source / "SKILL.md").is_file():
            raise ValueError(f"Invalid skill source: {source}")
        for child in source.rglob("*"):
            if linked(child) or not (child.is_dir() or child.is_file()):
                raise ValueError(f"Unsafe source entry: {child}")
        items.append(Item(source, skills / name, mode))

    if commands:
        prompts = source_path(repo, "commands/prompts")
        files = sorted(prompts.glob("fe-*.md"))
        if not files:
            raise ValueError(f"No generated commands in {prompts}")
        for file in files:
            source_path(repo, file.relative_to(repo).as_posix())
            if not re.fullmatch(r"fe-[a-z0-9]+(?:-[a-z0-9]+)*\.md", file.name):
                raise ValueError(f"Invalid command name: {file.name}")
            if not file.read_text(encoding="utf-8-sig").strip():
                raise ValueError(f"Empty prompt: {file}")
            if target == "antigravity":
                items.append(Item(file, skills / file.stem, "command-skill"))
            else:
                folder = "prompts" if target == "codex" else "commands"
                items.append(Item(file, skills.parent / folder / file.name, "prompt"))
    return items


def preflight(repo, skills, items, backup_existing):
    host = skills.parent
    backups = host / "skill-backups"
    protected = [repo / "skills.json", repo / "LICENSE", *(i.source for i in items)]
    if any(overlap(backups, src) for src in protected):
        raise ValueError("Backup and source paths overlap")
    pending = []
    conflicts = set()
    seen = set()
    for item in items:
        dest = item.dest
        root = host if item.kind == "prompt" else skills
        if not within(dest, root) or not within(dest.parent.resolve(), root):
            raise ValueError(f"Destination escapes root: {dest}")
        if linked(dest.parent) or (dest.parent.exists() and not dest.parent.is_dir()):
            raise ValueError(f"Unsafe destination parent: {dest.parent}")
        if any(overlap(dest, src) for src in protected) or overlap(dest, backups):
            raise ValueError(f"Source, backup or destination overlap: {dest}")
        key = str(dest).casefold()
        if key in seen:
            raise ValueError(f"Duplicate destination: {dest}")
        seen.add(key)
        if linked(dest) and item.kind in ("copy", "link") and dest.resolve() == item.source:
            print(f"Skipped: {dest} already linked")
            continue
        if os.path.lexists(dest):
            if not backup_existing:
                raise ValueError(f"Target already exists: {dest}. Use --backup-existing.")
            conflicts.add(dest)
        pending.append(item)

    if conflicts and (linked(backups) or (backups.exists() and not backups.is_dir())):
        raise ValueError(f"Unsafe backup directory: {backups}")
    now = datetime.now()
    # Keep successive installations in the same second separate.
    while True:
        backup = backups / now.strftime("%Y%m%d-%H%M%S")
        if not os.path.lexists(backup):
            break
        now += timedelta(seconds=1)
    return pending, conflicts, backup


def adapt(text, skills):
    host = skills.parent.as_posix()
    skill_path = json.dumps(skills.as_posix(), ensure_ascii=False)
    host_path = json.dumps(host, ensure_ascii=False)
    return (text.replace("~/.codex/skills", skills.as_posix())
            .replace("~/.codex", host)
            .replace('Path.home() / ".codex" / "skills"', f'Path({skill_path})')
            .replace('Path.home() / ".codex"', f'Path({host_path})'))


def create_link(source, dest):
    if os.name == "nt":
        # Expand quoted paths once, with delayed expansion and cmd AutoRun disabled.
        env = dict(os.environ, ZYNTAX_SRC=str(source), ZYNTAX_DST=str(dest))
        subprocess.run('cmd.exe /d /v:off /c mklink /J "%ZYNTAX_DST%" "%ZYNTAX_SRC%"',
                       env=env, check=True, stdout=subprocess.DEVNULL)
    else:
        os.symlink(source, dest, target_is_directory=True)


def install_item(item, repo, skills, target, created):
    dest = item.dest
    if item.kind == "link":
        create_link(item.source, dest)
        created.append(dest)
        return
    if item.kind == "prompt":
        output = dest
    else:
        dest.mkdir()
        created.append(dest)
        output = dest / "SKILL.md"
    if item.kind == "copy":
        shutil.copytree(item.source, dest, dirs_exist_ok=True, symlinks=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copy2(repo / "LICENSE", dest / "LICENSE")
        if target != "codex":
            for path in dest.rglob("*"):
                if path.suffix.lower() in TEXT_TYPES and path.is_file():
                    text = adapt(path.read_text(encoding="utf-8-sig"), skills)
                    path.write_bytes(text.encode("utf-8"))
    else:
        text = item.source.read_text(encoding="utf-8-sig")
        if target != "codex":
            text = adapt(text, skills)
        with output.open("xb") as stream:
            if output == dest:
                created.append(dest)
            stream.write(text.encode("utf-8"))


def rollback(created, moved, directories):
    errors = []
    for path in reversed(created):
        try:
            if path.is_symlink() or path.is_file():
                path.unlink()
            elif linked(path):
                path.rmdir()  # Windows junction; never recurse through it
            else:
                shutil.rmtree(path)
        except OSError as exc:
            errors.append(str(exc))
    for backup, dest in reversed(moved):
        try:
            if os.path.lexists(dest):
                raise FileExistsError(f"Cannot restore {backup}: {dest} occupied")
            backup.rename(dest)
        except OSError as exc:
            errors.append(str(exc))
    for path in reversed(directories):
        try:
            path.rmdir()  # Only remove empty directories created by this transaction.
        except OSError:
            pass
    if errors:
        print("Rollback incomplete: " + "; ".join(errors), file=sys.stderr)


def install(args):
    mode = args.mode or ("link" if args.target == "codex" else "copy")
    if args.target != "codex" and mode == "link":
        raise ValueError("Non-Codex targets require --mode copy")
    if args.target == "custom" and not args.skills_root:
        raise ValueError("Custom target requires --skills-root")
    repo = args.repo_root.expanduser().resolve(strict=True)
    root = args.skills_root or Path.home() / HOSTS[args.target] / "skills"
    root = root.expanduser().absolute()
    if linked(root) or root.name in ("", ".."):
        raise ValueError(f"Unsafe skills root: {root}")
    skills = root.parent.resolve() / root.name
    items = plan(repo, skills, args.target, mode, args.install_commands)
    pending, conflicts, backup = preflight(repo, skills, items, args.backup_existing)
    for item in pending:
        if item.dest in conflicts:
            print(f"backup {item.dest} -> {item.backup_path(backup)}")
        print(f"{item.kind} {item.source} -> {item.dest}")
    if args.dry_run:
        print(f"Dry run: {len(pending)} planned, {len(conflicts)} backups, no writes")
        return

    created, moved, directories = [], [], []

    def ensure_dir(path):
        if not path.exists():
            if path == path.parent:
                raise FileNotFoundError(f"Unavailable volume: {path}")
            ensure_dir(path.parent)
            path.mkdir()
            directories.append(path)

    try:
        if conflicts:
            ensure_dir(backup.parent)
            backup.mkdir()
            directories.append(backup)
        for item in pending:
            ensure_dir(item.dest.parent)
            if item.dest in conflicts:
                saved = item.backup_path(backup)
                ensure_dir(saved.parent)
                if os.path.lexists(saved):
                    raise FileExistsError(f"Backup collision: {saved}")
                item.dest.rename(saved)
                moved.append((saved, item.dest))
            install_item(item, repo, skills, args.target, created)
    except BaseException:
        rollback(created, moved, directories)
        raise
    print(f"Installed {len(created)}, skipped {len(items) - len(pending)}, backed up {len(moved)}")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--target", choices=(*HOSTS, "custom"), default="codex")
    parser.add_argument("--skills-root", type=Path)
    parser.add_argument("--mode", choices=("link", "copy"))
    parser.add_argument("--backup-existing", action="store_true")
    parser.add_argument("--install-commands", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    try:
        install(parser.parse_args(argv))
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"install: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
