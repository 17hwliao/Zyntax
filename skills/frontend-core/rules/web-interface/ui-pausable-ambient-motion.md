---
id: ui-pausable-ambient-motion
title: 为持续装饰动画提供暂停和休眠路径
category: web-interface
impact: LOW-MEDIUM
impactDescription: 减少后台持续绘制，保留用户明确的暂停选择
appliesTo:
  - css
  - vanilla-js
  - html
tags:
  - motion
  - visibility
  - pause
relatedReferences:
  - ../../references/accessibility-and-input.md
  - ../../references/performance.md
---

# 为持续装饰动画提供暂停和休眠路径

## 规则说明

循环装饰应允许用户主动暂停，还要响应页面隐藏和系统减少动态效果。把三个条件合并计算，恢复可见时不能覆盖手动暂停意图。

## 反例（Incorrect）

```js
function decorate(node) {
  node.animate([{ opacity: 0.6 }, { opacity: 1 }], {
    duration: 3000, iterations: Infinity, direction: 'alternate'
  })
}
```

## 正例（Correct）

```js
function decorate(node, button) {
  const controller = new AbortController()
  const options = { signal: controller.signal }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const animation = node.animate([{ opacity: 0.6 }, { opacity: 1 }], {
    duration: 3000, iterations: Infinity, direction: 'alternate'
  })
  let paused = false
  function sync() {
    button.disabled = reduced.matches
    button.textContent = reduced.matches ? '已按系统设置停用动画'
      : paused ? '继续动画' : '暂停动画'
    if (reduced.matches) animation.cancel()
    else if (paused || document.hidden) animation.pause()
    else animation.play()
  }
  button.addEventListener('click', () => { paused = !paused; sync() }, options)
  document.addEventListener('visibilitychange', sync, options)
  reduced.addEventListener('change', sync, options)
  sync()
  return () => { controller.abort(); animation.cancel() }
}
```

## 验证与权衡

- **如何验证**：键盘暂停后切到后台再返回，确认仍暂停。运行中切换系统设置，观察 getAnimations 与时间轴，卸载后无残余动画。
- **适用权衡**：按钮放在装饰元素外，使用原生非提交按钮。一次性短反馈不必有常驻开关，仍需尊重减少动态效果。
