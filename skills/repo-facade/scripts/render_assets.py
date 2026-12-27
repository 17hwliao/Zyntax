#!/usr/bin/env python3
"""Render product-grade visual facade assets:
1. 1280x640 Open Graph social-preview.png
   - Uses Pillow (2x supersampled with Chinese/English fonts) when available.
   - Falls back cleanly to a zero-dependency pure Python stdlib 1280x640 PNG
     renderer so CI environments without Pillow stay 100% green.
2. 96x96 vector readme-mark.svg
"""

from __future__ import annotations

import argparse
import html
import json
import struct
import zlib
from pathlib import Path
from typing import Any

from facade_rules import STDLIB_PLACEHOLDER_MARKER

try:
    from PIL import Image, ImageDraw, ImageFont

    HAS_PILLOW = True
except ImportError:  # pragma: no cover - exercised in stdlib-only CI
    Image = None  # type: ignore[assignment]
    ImageDraw = None  # type: ignore[assignment]
    ImageFont = None  # type: ignore[assignment]
    HAS_PILLOW = False

THEME_PRESETS: dict[str, dict[str, str]] = {
    "emerald": {
        "bg": "#f6faf8",
        "surface": "#ffffff",
        "ink": "#182220",
        "muted": "#50635d",
        "border": "#d2e2dc",
        "accent": "#18745a",
        "accent_soft": "#e3f3ed",
        "accent_ink": "#0f4f3d",
        "chrome": "#232a28",
    },
    "crimson-ink": {
        "bg": "#faf6f2",
        "surface": "#ffffff",
        "ink": "#17171b",
        "muted": "#57555f",
        "border": "#e3d9cf",
        "accent": "#d93848",
        "accent_soft": "#fde9eb",
        "accent_ink": "#9e1f2c",
        "chrome": "#19191f",
    },
    "cobalt-tech": {
        "bg": "#f4f7fb",
        "surface": "#ffffff",
        "ink": "#141d2b",
        "muted": "#4b5b73",
        "border": "#d4dfee",
        "accent": "#2563eb",
        "accent_soft": "#e5efff",
        "accent_ink": "#1a47a8",
        "chrome": "#182235",
    },
    "amber-editorial": {
        "bg": "#fdfaf3",
        "surface": "#ffffff",
        "ink": "#1f1a14",
        "muted": "#665a4b",
        "border": "#eadfcb",
        "accent": "#c96a12",
        "accent_soft": "#fdf0df",
        "accent_ink": "#8c4607",
        "chrome": "#292119",
    },
}

FONT_CANDIDATES_BOLD = [
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\segoeuib.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\segoeui.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
FONT_CANDIDATES_MONO = [
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
]


def load_font(candidates: list[str], size: int) -> Any:
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)


def wrap_text(draw: Any, text: str, font: Any, max_width: int, max_lines: int) -> list[str]:
    """Character-aware line wrapper that works cleanly for both Chinese and English."""
    lines: list[str] = []
    current = ""
    for ch in text.strip():
        if ch == "\n":
            if current:
                lines.append(current)
                current = ""
            continue
        candidate = current + ch
        if draw.textlength(candidate, font=font) <= max_width or not current:
            current = candidate
        else:
            if ch.isascii() and ch.isalnum() and " " in current:
                head, tail = current.rsplit(" ", 1)
                if len(tail) <= 18 and head.strip():
                    lines.append(head.strip())
                    current = tail + ch
                    continue
            lines.append(current.strip())
            current = ch.lstrip()
        if len(lines) >= max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current.strip())
    if len(lines) == max_lines and current and lines[-1] != current.strip():
        tail = lines[-1]
        while tail and draw.textlength(tail + "…", font=font) > max_width:
            tail = tail[:-1]
        lines[-1] = tail + "…"
    return lines


def render_svg_mark(profile: dict[str, Any], out_path: Path) -> None:
    theme_cfg = profile.get("theme", {})
    preset = THEME_PRESETS.get(theme_cfg.get("preset", "emerald"), THEME_PRESETS["emerald"])
    accent = theme_cfg.get("accent") or preset["accent"]
    glyph = html.escape((theme_cfg.get("mark_glyph") or profile["repo"][:2]).upper())
    title = html.escape(profile.get("display_name", profile["repo"]))

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  <rect x="4" y="4" width="88" height="88" rx="22" fill="{preset['surface']}" stroke="{preset['chrome']}" stroke-width="4"/>
  <path d="M6 28h84" stroke="{preset['chrome']}" stroke-width="3"/>
  <circle cx="20" cy="17" r="4" fill="#ff6058"/>
  <circle cx="33" cy="17" r="4" fill="#ffbd2e"/>
  <circle cx="46" cy="17" r="4" fill="#28c840"/>
  <rect x="18" y="38" width="60" height="42" rx="12" fill="{preset['accent_soft']}" stroke="{accent}" stroke-width="3"/>
  <text x="48" y="66" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="24" font-weight="800" fill="{preset['chrome']}">{glyph}</text>
</svg>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8", newline="\n")


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _render_stdlib_social_preview(profile: dict[str, Any], out_path: Path) -> None:
    """Zero-dependency pure Python 1280x640 PNG fallback when Pillow is not installed."""
    width, height = 1280, 640
    theme_cfg = profile.get("theme", {})
    preset = THEME_PRESETS.get(theme_cfg.get("preset", "emerald"), THEME_PRESETS["emerald"])
    accent = bytes(hex_to_rgb(theme_cfg.get("accent") or preset["accent"]))
    bg = bytes(hex_to_rgb(preset["bg"]))
    surface = bytes(hex_to_rgb(preset["surface"]))
    border = bytes(hex_to_rgb(preset["border"]))
    chrome = bytes(hex_to_rgb(preset["chrome"]))

    rows: list[bytes] = []
    for y in range(height):
        if y < 12:
            row = accent * width
        elif 48 <= y < height - 48:
            left_pad = bg * 48
            right_pad = bg * 48
            if y in (48, 49, height - 50, height - 49):
                mid = border * (width - 96)
            else:
                inner_w = width - 96
                # Left border (2) + pad (24) + accent bar (8) + card surface + right chrome block
                bar = accent * 8 if 82 <= y < height - 82 else surface * 8
                win_w = 360
                if 90 <= y < 132:
                    win_seg = chrome * win_w
                elif 132 <= y < height - 90:
                    win_seg = border * 2 + bg * (win_w - 4) + border * 2
                else:
                    win_seg = surface * win_w
                mid_gap = inner_w - (2 + 24 + 8 + win_w + 38)
                mid = border * 2 + surface * 24 + bar + surface * mid_gap + win_seg + surface * 36 + border * 2
            row = left_pad + mid + right_pad
        else:
            row = bg * width
        rows.append(b"\x00" + row)

    raw = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"tEXt", b"Software\x00" + STDLIB_PLACEHOLDER_MARKER)
        + _png_chunk(b"IDAT", zlib.compress(raw, level=6))
        + _png_chunk(b"IEND", b"")
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(png)


def render_social_preview(profile: dict[str, Any], out_path: Path, *, force_stdlib: bool = False) -> str:
    """Render 1280x640 Open Graph cover image. Returns backend name ('pillow' or 'stdlib')."""
    if force_stdlib or not HAS_PILLOW:
        _render_stdlib_social_preview(profile, out_path)
        return "stdlib"

    scale = 2
    w, h = 1280 * scale, 640 * scale

    theme_cfg = profile.get("theme", {})
    preset = THEME_PRESETS.get(theme_cfg.get("preset", "emerald"), THEME_PRESETS["emerald"])
    accent = hex_to_rgb(theme_cfg.get("accent") or preset["accent"])
    bg = hex_to_rgb(preset["bg"])
    surface = hex_to_rgb(preset["surface"])
    ink = hex_to_rgb(preset["ink"])
    muted = hex_to_rgb(preset["muted"])
    border = hex_to_rgb(preset["border"])
    accent_soft = hex_to_rgb(preset["accent_soft"])
    accent_ink = hex_to_rgb(preset["accent_ink"])
    chrome = hex_to_rgb(preset["chrome"])

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    dot_step = 36 * scale
    for gx in range(740 * scale, w - 30 * scale, dot_step):
        for gy in range(44 * scale, h - 44 * scale, dot_step):
            draw.ellipse((gx - 2 * scale, gy - 2 * scale, gx + 2 * scale, gy + 2 * scale), fill=border)

    draw.rectangle((0, 0, w, 12 * scale), fill=accent)

    pad = 48 * scale
    card_box = (pad, pad + 6 * scale, w - pad, h - pad)
    draw.rounded_rectangle(card_box, radius=24 * scale, fill=surface, outline=border, width=2 * scale)

    draw.rounded_rectangle(
        (pad + 26 * scale, pad + 34 * scale, pad + 34 * scale, h - pad - 34 * scale),
        radius=4 * scale,
        fill=accent,
    )

    f_mono_sm = load_font(FONT_CANDIDATES_MONO, 19 * scale)
    f_mono_xs = load_font(FONT_CANDIDATES_MONO, 16 * scale)
    f_title = load_font(FONT_CANDIDATES_BOLD, 54 * scale)
    f_sub = load_font(FONT_CANDIDATES_REG, 24 * scale)
    f_pill = load_font(FONT_CANDIDATES_BOLD, 18 * scale)
    f_card_lbl = load_font(FONT_CANDIDATES_MONO, 15 * scale)
    f_card_val = load_font(FONT_CANDIDATES_BOLD, 19 * scale)

    sp = profile.get("social_preview", {})
    eyebrow = sp.get("eyebrow") or f"{profile['owner']} / {profile['repo']}"
    title_text = sp.get("title") or profile["display_name"]
    subtitle_text = sp.get("subtitle") or profile["tagline"]
    pills = sp.get("pills") or profile.get("topics", [])[:4]
    cards = sp.get("cards") or [
        {"label": "VERSION", "value": profile.get("version", "v1.0.0")},
        {"label": "LICENSE", "value": profile.get("license", "Apache-2.0")},
        {"label": "TOPICS", "value": f"{len(profile.get('topics', []))} SEO Tags"},
    ]

    left_x = pad + 64 * scale
    left_max_w = 668 * scale

    eyebrow_text = f"  {eyebrow}  "
    ew = int(draw.textlength(eyebrow_text, font=f_mono_sm)) + 16 * scale
    ey = pad + 42 * scale
    draw.rounded_rectangle((left_x, ey, left_x + ew, ey + 36 * scale), radius=18 * scale, fill=accent_soft)
    draw.text((left_x + 8 * scale, ey + 7 * scale), eyebrow_text, font=f_mono_sm, fill=accent_ink)

    ty = ey + 56 * scale
    title_lines = wrap_text(draw, title_text, f_title, left_max_w, max_lines=2)
    for line in title_lines:
        draw.text((left_x, ty), line, font=f_title, fill=ink)
        ty += 68 * scale

    sy = ty + 14 * scale
    sub_lines = wrap_text(draw, subtitle_text, f_sub, left_max_w, max_lines=3)
    for line in sub_lines:
        draw.text((left_x, sy), line, font=f_sub, fill=muted)
        sy += 36 * scale

    px = left_x
    py = h - pad - 116 * scale
    for pill in pills[:5]:
        label = str(pill)
        pw = int(draw.textlength(label, font=f_pill)) + 28 * scale
        if px + pw > left_x + left_max_w:
            px = left_x
            py += 44 * scale
            if py > h - pad - 48 * scale:
                break
        draw.rounded_rectangle(
            (px, py, px + pw, py + 36 * scale),
            radius=10 * scale,
            fill=bg,
            outline=border,
            width=2 * scale,
        )
        draw.text((px + 14 * scale, py + 7 * scale), label, font=f_pill, fill=chrome)
        px += pw + 12 * scale

    rx1 = w - pad - 408 * scale
    ry1 = pad + 42 * scale
    rx2 = w - pad - 36 * scale
    ry2 = h - pad - 42 * scale
    draw.rounded_rectangle((rx1, ry1, rx2, ry2), radius=18 * scale, fill=bg, outline=border, width=2 * scale)

    draw.rounded_rectangle((rx1, ry1, rx2, ry1 + 42 * scale), radius=18 * scale, fill=chrome)
    draw.rectangle((rx1, ry1 + 24 * scale, rx2, ry1 + 42 * scale), fill=chrome)
    for idx, dot_col in enumerate(((255, 96, 88), (255, 189, 46), (40, 200, 64))):
        cx = rx1 + (22 + idx * 18) * scale
        cy = ry1 + 21 * scale
        draw.ellipse((cx - 5 * scale, cy - 5 * scale, cx + 5 * scale, cy + 5 * scale), fill=dot_col)
    draw.text(
        (rx1 + 84 * scale, ry1 + 12 * scale),
        f"{profile['repo']} · {profile.get('version', 'v1.0.0')}",
        font=f_mono_xs,
        fill=(235, 240, 245),
    )

    cy = ry1 + 64 * scale
    inner_x1 = rx1 + 20 * scale
    inner_x2 = rx2 - 20 * scale
    for card in cards[:3]:
        box_h = 98 * scale
        draw.rounded_rectangle(
            (inner_x1, cy, inner_x2, cy + box_h),
            radius=12 * scale,
            fill=surface,
            outline=border,
            width=2 * scale,
        )
        draw.rectangle((inner_x1, cy + 16 * scale, inner_x1 + 5 * scale, cy + box_h - 16 * scale), fill=accent)
        draw.text((inner_x1 + 18 * scale, cy + 16 * scale), str(card["label"]).upper(), font=f_card_lbl, fill=accent_ink)
        val_lines = wrap_text(draw, str(card["value"]), f_card_val, (inner_x2 - inner_x1) - 34 * scale, max_lines=2)
        vy = cy + 46 * scale
        for vline in val_lines:
            draw.text((inner_x1 + 18 * scale, vy), vline, font=f_card_val, fill=ink)
            vy += 24 * scale
        cy += box_h + 16 * scale

    draw.text(
        (inner_x1, ry2 - 34 * scale),
        f"github.com/{profile['owner']}/{profile['repo']}",
        font=f_mono_xs,
        fill=muted,
    )

    final_img = img.resize((1280, 640), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, format="PNG", optimize=True)
    return "pillow"


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 1280x640 social-preview.png and 96x96 readme-mark.svg.")
    parser.add_argument("--profile", required=True, help="Path to repo facade profile JSON.")
    parser.add_argument("--out-dir", required=True, help="Output assets directory.")
    parser.add_argument("--stdlib-only", action="store_true", help="Force pure-stdlib PNG backend.")
    args = parser.parse_args()

    profile = json.loads(Path(args.profile).read_text(encoding="utf-8-sig"))
    out_dir = Path(args.out_dir)
    svg_path = out_dir / "readme-mark.svg"
    png_path = out_dir / "social-preview.png"

    render_svg_mark(profile, svg_path)
    backend = render_social_preview(profile, png_path, force_stdlib=args.stdlib_only)
    print(f"OK: Rendered {svg_path}")
    print(f"OK: Rendered {png_path} (1280x640, backend={backend})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
