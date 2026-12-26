---
id: ui-shaped-focus-and-safe-box
title: 为异形控件保留外层焦点环与文字安全盒
category: web-interface
impact: HIGH
impactDescription: 防止尖尾侵入正文和裁剪键盘焦点
appliesTo:
  - css
  - html
  - vanilla-js
tags:
  - focus-visible
  - clip-path
  - safe-box
relatedReferences:
  - ../../references/accessibility-and-input.md
  - ../../references/performance.md
---

# 为异形控件保留外层焦点环与文字安全盒

## 规则说明

可聚焦外层提供完整的矩形命中区和可见轮廓。只裁切内部装饰，文字和操作保持正向。尖尾宽度、折边振幅和文字内边距使用相同的像素坐标，SVG 按实际宽高重绘，避免拉伸固定比例图形。

## 反例（Incorrect）

```css
button { clip-path: polygon(0 0,100% 0,80% 100%,0 100%); padding: 0; }
button:focus-visible { outline: 3px solid currentColor; }
```

## 正例（Correct）

```css
.action { position: relative; isolation: isolate; min-width: 44px; min-height: 44px; padding: 10px 22px; }
.action::before {
  content: ""; position: absolute; inset: 0; z-index: -1;
  background: var(--surface);
  clip-path: polygon(8px 0,100% 0,calc(100% - 8px) 100%,0 100%);
}
.action:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
.bubble { padding: 18px 22px 18px 40px; overflow-wrap: anywhere; }
.bubble.right { padding-inline: 22px 40px; }
@media (max-width: 480px) {
  .action, .sticker { transform: none; }
}
```

## 验证与权衡

- **如何验证**：在 320、360、390、430px 和桌面视口切换长文本、图片和 200% 缩放。沿 Tab 路径量测外框、焦点偏移和祖先滚动裁切区，确认焦点环完整，命中区至少 44×44px。24px 尖尾侧留 40px，其他边保留 18–24px，折边振幅不超过 8px。
- **适用权衡**：仅在内部装饰上用 clip-path。复合输入框由未裁切的外层显示单一焦点环，子按钮仍需独立焦点。空间不足时先取消倾斜、折行和缩减装饰。
