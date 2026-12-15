---
id: ui-scroll-margin-and-overscroll
title: 让锚点避开固定栏并隔离抽屉滚动
category: web-interface
impact: HIGH
impactDescription: 保持跳转目标可见，减少滚动到边缘时背景误动
appliesTo:
  - css
  - html
tags:
  - anchor
  - overscroll
  - focus
relatedReferences:
  - ../../references/accessibility-and-input.md
  - ../../references/testing-and-verification.md
---

# 让锚点避开固定栏并隔离抽屉滚动

## 规则说明

固定栏会遮住对齐到滚动容器顶部的标题，弹层触底时剩余手势又可能传给页面。让标题共享真实栏高，给有高度限制的抽屉滚动区设置滚动链边界。

## 反例（Incorrect）

```css
.bar { position: fixed; top: 0; height: 4rem; }
.drawer { overflow: auto; }
section h2 { margin-top: 1rem; }
```

## 正例（Correct）

```css
:root { --bar-size: 4rem; }
@media (max-width: 32rem) { :root { --bar-size: 6rem; } }
.bar { position: fixed; inset: 0 0 auto; block-size: var(--bar-size); }
main { padding-block-start: var(--bar-size); }
main :where(h2, h3)[id] { scroll-margin-top: calc(var(--bar-size) + .5rem); }
.drawer {
  max-block-size: 80vh;
  max-block-size: 80dvh;
  overflow-y: auto;
  overscroll-behavior: contain;
}
```

## 验证与权衡

- **如何验证**：用深链接、键盘目录和缩放分别定位首末标题。让长抽屉滚至两端继续滑动，比较背景 scrollY，并单测短抽屉。
- **适用权衡**：栏高动态变化时从实际布局取值。短内容可能没有滚动区，模态层仍需独立处理背景不可交互、滚动锁定和关闭后焦点恢复。
