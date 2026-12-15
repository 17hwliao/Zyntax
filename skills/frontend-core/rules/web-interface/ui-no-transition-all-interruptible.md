---
id: ui-no-transition-all-interruptible
title: 限定过渡属性并允许连续反向操作
category: web-interface
impact: MEDIUM
impactDescription: 减少布局抖动，避免动画中断导致交互卡住
appliesTo:
  - css
  - html
tags:
  - transition
  - interruption
  - reduced-motion
relatedReferences:
  - ../../references/performance.md
  - ../../references/accessibility-and-input.md
---

# 限定过渡属性并允许连续反向操作

## 规则说明

悬停提示或选择标记频繁切换时，宽泛过渡会把后续新增的布局属性也纳入插值。先提交真实选择状态，用 transform 和 opacity 表现状态，允许浏览器从当前帧反向，无需等待结束事件解锁。

## 反例（Incorrect）

```html
<style>
  label { transition: all .4s; }
  input:checked + label { padding-left: 2rem; }
</style>
<input id="wide" type="checkbox"><label for="wide">宽视图</label>
```

## 正例（Correct）

```html
<style>
  .mark { display: inline-block; opacity: 0; transform: scale(.8);
    transition: opacity 120ms ease, transform 160ms ease; }
  #wide:checked + label .mark { opacity: 1; transform: scale(1); }
  @media (prefers-reduced-motion: reduce) {
    .mark { transition: none; }
  }
</style>
<input id="wide" type="checkbox">
<label for="wide">宽视图 <span class="mark" aria-hidden="true">✓</span></label>
```

## 验证与权衡

- **如何验证**：在过渡中快速点击、按空格反向并切到减少动态效果，检查勾选状态立即生效。用 Performance 确认没有逐帧布局。
- **适用权衡**：合成属性也有纹理成本，避免批量常驻 will-change。真正离场的可交互内容还需同步管理焦点和命中区域。
