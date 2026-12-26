---
id: render-batch-geometry-observer
title: 共享尺寸观察器并分批读写动态几何
category: rendering-performance
impact: HIGH
impactDescription: 避免列表逐项同步布局和卸载后残留的绘制任务
appliesTo:
  - vanilla-js
  - react
  - typescript
tags:
  - resize-observer
  - layout
  - animation-frame
relatedReferences:
  - ../../references/performance.md
  - ../../references/async-lifecycle.md
---

# 共享尺寸观察器并分批读写动态几何

## 规则说明

同一页面的动态轮廓共用一个 ResizeObserver。回调把目标加入集合，每帧先读完整批边界，再写独立的装饰层。尺寸无变化时跳过写入，形态或方向变化时主动使缓存失效。装饰层绝对定位，不能反过来撑大被观察元素。

## 反例（Incorrect）

```js
for (const card of cards) {
  new ResizeObserver(() => {
    draw(card, card.getBoundingClientRect())
  }).observe(card)
}
```

## 正例（Correct）

```js
const dirty = new Set()
const sizes = new WeakMap()
let frame = null
function flush() {
  frame = null
  const writes = []
  for (const el of dirty) {
    if (!el.isConnected) continue
    const { width, height } = el.getBoundingClientRect()
    const prev = sizes.get(el)
    if (!width || !height || (prev?.width === width && prev.height === height)) continue
    writes.push({ el, width, height })
  }
  dirty.clear()
  for (const { el, width, height } of writes) {
    draw(el, { width, height })
    sizes.set(el, { width, height })
  }
}
const observer = new ResizeObserver(entries => {
  for (const { target } of entries) dirty.add(target)
  frame ??= requestAnimationFrame(flush)
})
function attach(el) {
  observer.observe(el, { box: 'border-box' })
  return () => {
    observer.unobserve(el)
    dirty.delete(el)
    sizes.delete(el)
  }
}
function dispose() {
  observer.disconnect()
  if (frame !== null) cancelAnimationFrame(frame)
  frame = null
  dirty.clear()
}
```

## 验证与权衡

- **如何验证**：连续缩放、加载图片、切换隐藏视图并移除节点。记录同一帧的读写顺序与路径更新次数，重复刷新相同尺寸应无写入。React 组件卸载调用 attach 返回的清理函数，最后一个使用方退出时再销毁共享观察器。
- **适用权衡**：普通切角优先用 CSS。需要实测像素的折线才引入观察器，旋转和缩放放在装饰子层，避免变换后的包围盒影响测量。
