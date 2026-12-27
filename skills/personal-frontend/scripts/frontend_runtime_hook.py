#!/usr/bin/env python3
"""Inject the personal-frontend delivery gate for relevant UI prompts."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path


SKILL_FILE = Path.home() / ".codex" / "skills" / "personal-frontend" / "SKILL.md"
REPO_FACADE_SKILL_FILE = Path.home() / ".codex" / "skills" / "repo-facade" / "SKILL.md"
STATE_DIR = Path.home() / ".codex" / "state" / "personal-frontend-runtime"
ARM_TTL_SECONDS = 12 * 60 * 60

EXPLICIT_SKILL = re.compile(r"(?<![\w./\\-])\$personal-frontend\b", re.IGNORECASE)
SKILL_USE = re.compile(
    r"(?:使用|调用|加载|应用|启用|按照|use|load|apply|invoke)\s+"
    r"(?:\$)?personal-frontend\b",
    re.IGNORECASE,
)
NEGATED_SKILL = re.compile(
    r"(?:不要(?:使用|调用|启用)?|无需|不用|不使用|不启用|禁止|别(?:再)?使用|"
    r"not\s+use|don't\s+use|do\s+not\s+use|without\s+using)\s*"
    r"(?:\$)?personal-frontend\b",
    re.IGNORECASE,
)

EXPLICIT_REPO_FACADE = re.compile(
    r"(?:(?<![\w./\\-])\$repo-facade\b|"
    r"(?:使用|调用|加载|应用|启用|按照|走|use|load|apply|invoke)\s+(?:\$)?repo-facade\b)",
    re.IGNORECASE,
)
NEGATED_REPO_FACADE = re.compile(
    r"(?:不要(?:使用|调用|启用|走)?|无需|不用|不使用|不启用|禁止|别(?:再)?使用|"
    r"not\s+use|don't\s+use|do\s+not\s+use|without\s+using)\s*"
    r"(?:(?:\$)?repo-facade\b|仓库门面(?:链路)?|门面升级(?:链路)?)",
    re.IGNORECASE,
)
REPO_FACADE_TERMS = re.compile(
    r"(?:(?:我的)?(?:全部|所有|当前|这个|开源|github\s*)?仓库(?:的)?(?:门面)?升级|"
    r"升级(?:我的)?(?:全部|所有|当前|这个|开源|github\s*)?仓库|"
    r"(?:开源|github|项目|代码)?仓库(?:的)?(?:产品级)?(?:门面|包装|美化|体检|seo)|"
    r"(?:产品级|开源)?门面(?:升级|改造|体检|链路|优化)|"
    r"\b(?:github\s*seo|repo(?:sitory)?\s*(?:facade|upgrade|polish|seo)|social\s*preview)\b)",
    re.IGNORECASE,
)

UI_TERMS = re.compile(
    r"(?:前端|网页|网站|页面|界面|样式|视觉|"
    r"布局|按钮|动效|动画|转场|切屏|交互|响应式|主题|配色|"
    r"\b(?:change|update|redesign|adjust|polish)\s+(?:the\s+)?"
    r"(?:theme(?:\s+colors?)?|colors?|navbar|nav\s+bar|landing\s+page|page)\b|"
    r"\b(?:theme\s+colors?|color\s+scheme|landing\s+page|navbar|nav\s+bar)\b|"
    r"\b(?:frontend|front-end|web|ui|ux|css|html|react|vue|svelte|next(?:\.js)?|"
    r"nuxt|vite|tailwind|button|animation|transition|layout|styling)\b)",
    re.IGNORECASE,
)

WEAK_UI_TERMS = re.compile(
    r"(?:组件|\bcomponents?\b)",
    re.IGNORECASE,
)

FOLLOW_UP_TERMS = re.compile(
    r"(?:继续|接着|再改|调整|优化|修复|修改|改成|补齐|补上|重做|重构|"
    r"\bcontinue\b|\badjust\b|\bfix\b|\bchange\b|\bpolish\b|\brefactor\b)",
    re.IGNORECASE,
)

BACKEND_TERMS = re.compile(
    r"(?:后端|数据库|服务端|接口|鉴权|认证|授权|登录|会话|权限|角色|"
    r"迁移|缓存|中间件|队列|任务调度|幂等|事务|日志|监控|部署|容器|"
    r"\bbackend\b|\bapi\b|\bsql\b|\borm\b|\bqueue\b|\bcache\b|\bauth\b|"
    r"\bjwt\b|\boauth\b|\bmigration\b|\bwebhook\b|\bexpress\b|"
    r"\bnest(?:js)?\b|\bfastapi\b|\bprisma\b|\bredis\b|\bdocker\b|\bk8s\b)",
    re.IGNORECASE,
)

PERSONAL_ROOT_HINTS = (
    "\\documents\\chatgpt\\",
    "/documents/chatgpt/",
)


def event_prompt(event: dict) -> str:
    for key in ("prompt", "user_prompt", "message"):
        value = event.get(key)
        if isinstance(value, str):
            return value
    return ""


def looks_like_personal_workspace(cwd: str) -> bool:
    normalized = cwd.replace("\\", "/").lower()
    return any(
        hint.replace("\\", "/").lower() in normalized
        for hint in PERSONAL_ROOT_HINTS
    )


def looks_like_frontend_project(cwd: str) -> bool:
    root = Path(cwd) if cwd else Path.cwd()
    if not root.is_dir():
        return False

    package_file = root / "package.json"
    if package_file.is_file():
        try:
            package = json.loads(package_file.read_text(encoding="utf-8-sig"))
            if not isinstance(package, dict):
                return False
            dependencies = {
                **(package.get("dependencies") or {}),
                **(package.get("devDependencies") or {}),
            }
            if any(
                name in dependencies
                for name in (
                    "react",
                    "react-dom",
                    "vue",
                    "svelte",
                    "next",
                    "nuxt",
                    "vite",
                    "tailwindcss",
                )
            ):
                return True
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    return any(
        (root / marker).exists()
        for marker in ("index.html", "src/App.tsx", "src/App.vue", "src/main.ts")
    )


def state_file(session_id: str) -> Path:
    digest = hashlib.sha256(session_id.encode("utf-8")).hexdigest()
    return STATE_DIR / f"{digest}.json"


def read_armed(session_id: str, cwd: str) -> bool:
    if not session_id:
        return False
    path = state_file(session_id)
    try:
        state = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(state, dict):
            return False
        updated = float(state.get("updated_at", 0))
        same_project = str(state.get("cwd", "")).lower() == cwd.lower()
        return bool(
            state.get("armed")
            and same_project
            and time.time() - updated <= ARM_TTL_SECONDS
        )
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def arm(session_id: str, cwd: str) -> None:
    if not session_id:
        return
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        path = state_file(session_id)
        temp = path.with_suffix(".tmp")
        temp.write_text(
            json.dumps(
                {"armed": True, "cwd": cwd, "updated_at": time.time()},
                ensure_ascii=False,
                separators=(",", ":"),
            )
            + "\n",
            encoding="utf-8",
        )
        os.replace(temp, path)
    except OSError:
        pass


def disarm(session_id: str) -> None:
    if not session_id:
        return
    try:
        path = state_file(session_id)
        if path.exists():
            path.unlink()
    except OSError:
        pass


def build_repo_facade_context() -> str:
    skill = str(REPO_FACADE_SKILL_FILE)
    checklist = str(REPO_FACADE_SKILL_FILE.parent / "references" / "facade-checklist.md")
    pipeline = str(REPO_FACADE_SKILL_FILE.parent / "scripts" / "run_pipeline.py")
    return (
        "【repo-facade 自动门面升级链路】"
        f"检测到仓库升级/门面需求，默认直接执行 `{skill}` 与 `{checklist}`（无需斜杠命令）。\n"
        f"执行步骤：1) 用 `audit_repo.py` 做 10 维度 100 分体检；2) 通过 `{pipeline}` 在本地 `staging/<repo>/` 生成 README（含 raw 外链、FAQ、English Overview）、1280×640 Social Preview、SVG 图标、脱敏 Issue 模板、防密钥泄漏 `release_guard.py` 与 `ABOUT_METADATA.json` 并过 `verify_facade.py` 门禁；"
        "3) `apply_staging.ps1` / `sync_github_about.ps1` 默认 Dry-Run，确认后再写入目标分支或远端。\n"
        "红线：严禁黑帽 SEO 隐藏文本、严禁泄漏密钥、未获授权严禁推送远端，且显式禁用 `personal-frontend` 个人漫画视觉覆盖。"
    )


def build_context() -> str:
    skill = str(SKILL_FILE)
    return (
        "【personal-frontend 运行时门禁】"
        f"规划或修改前先执行 `{skill}`，并读 "
        "`references/visual-style.md`、`references/components.md`、`references/layouts.md`、`references/transitions.md`。\n"
        "先尊重用户指定风格和既有设计；局部修复不换肤。新建个人界面默认采用抽象漫画分镜造型（有指向尖尾与折来折去的不规则折面轮廓、网点折线背景、斜切控件，拒绝呆板方正条条框框，不用毛玻璃与辉光），并按用途选择明暗、布局、排版、密度和配色，不锁死明黄撞色；仅明确指定黑红 Neon 或延续既有 Neon 项目时采用该风格，其他情况禁止默认使用黑底红字、绯红强调、细网格背景或红光辉光。"
        "强制交付：1) 多视图用跟随项目底色的像素网格遮罩切屏（覆盖→交换→揭示），淡入、上移或缩放不能替代；2) 提供 primary、secondary、ghost、danger、icon 五类按钮；3) 普通按钮与按钮式链接默认接入 CARD_HOVER，处理静音、禁用、键盘、触摸、隐藏和卸载；4) 桌面与 320–430px 实测矩形与交互。客户品牌、既有设计系统或非 UI 任务按例外处理，不改无关页面。"
    )


def main() -> int:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            return 0
    except (ValueError, OSError):
        return 0

    if event.get("hook_event_name") != "UserPromptSubmit":
        return 0

    prompt = event_prompt(event)
    cwd = str(event.get("cwd") or Path.cwd())
    session_id = str(event.get("session_id") or "")

    wants_repo_facade = bool(
        EXPLICIT_REPO_FACADE.search(prompt) or REPO_FACADE_TERMS.search(prompt)
    ) and not bool(NEGATED_REPO_FACADE.search(prompt))
    if wants_repo_facade:
        disarm(session_id)
        result = {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": build_repo_facade_context(),
            }
        }
        print(json.dumps(result, ensure_ascii=False))
        return 0

    if NEGATED_SKILL.search(prompt):
        return 0

    explicit = bool(EXPLICIT_SKILL.search(prompt) or SKILL_USE.search(prompt))
    explicit = explicit and not bool(NEGATED_SKILL.search(prompt))
    strong_ui_task = bool(UI_TERMS.search(prompt))
    weak_ui_task = bool(WEAK_UI_TERMS.search(prompt))
    personal_project = looks_like_personal_workspace(cwd)
    frontend_project = looks_like_frontend_project(cwd)
    armed = read_armed(session_id, cwd)

    backend_only = bool(BACKEND_TERMS.search(prompt)) and not strong_ui_task
    follow_up = (
        armed
        and personal_project
        and not backend_only
        and bool(FOLLOW_UP_TERMS.search(prompt))
    )
    should_arm = explicit or (
        personal_project
        and not backend_only
        and (
            strong_ui_task
            or (frontend_project and weak_ui_task)
            or follow_up
        )
    )
    if should_arm:
        arm(session_id, cwd)
    else:
        return 0

    result = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": build_context(),
        }
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
