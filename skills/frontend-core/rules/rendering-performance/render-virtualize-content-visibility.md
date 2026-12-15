---
id: render-virtualize-content-visibility
title: 测量长列表后再选择跳过绘制或虚拟化
category: rendering-performance
impact: HIGH
impactDescription: 减少屏外布局与绘制，同时保留原有键盘路径
appliesTo:
  - css
  - html
tags:
  - virtualization
  - content-visibility
  - focus
relatedReferences:
  - ../../references/performance.md
  - ../../references/accessibility-and-input.md
---

# 测量长列表后再选择跳过绘制或虚拟化

## 规则说明

若跟踪显示瓶颈是屏外排版，先按有意义的段落启用按需渲染，保留 DOM 和自然焦点顺序。用实测典型块高估算初始占位，浏览器可记住已渲染高度。若瓶颈是节点内存，再考虑只挂载可见窗口和缓冲区。

## 反例（Incorrect）

```css
.result-group { display: block; }
.result-group.offscreen { display: none; }
```

## 正例（Correct）

```css
.result-group {
  content-visibility: auto;
  contain-intrinsic-size: auto 28rem;
}
.result-group:focus-within,
.result-group:target {
  content-visibility: visible;
}
.result-group :focus-visible { outline: 2px solid currentColor; }
```

## 验证与权衡

- **如何验证**：移除按滚动位置隐藏分组的逻辑。比较同批数据的布局耗时、节点数和滚动条跳变，逐组 Tab、反向 Tab、查找文本并测试深链接。
- **适用权衡**：少量条目直接渲染。虚拟化按稳定 ID 保留焦点行，先挂载目标再移动焦点，另验动态行高、读屏位置和查找能力。
