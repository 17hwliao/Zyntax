---
id: ui-tabular-nums-layout-stability
title: 为动态数字、图片和异步区块预留空间
category: web-interface
impact: HIGH
impactDescription: 减少数据刷新与资源解码时相邻内容的位移
appliesTo:
  - css
  - html
tags:
  - cls
  - tabular-nums
  - aspect-ratio
relatedReferences:
  - ../../references/performance.md
  - ../../references/accessibility-and-input.md
---

# 为动态数字、图片和异步区块预留空间

## 规则说明

先在布局偏移轨迹中确认是数字宽度、图片固有尺寸还是异步块高度在变化。等宽数字只能稳定同位数的字形，还要按本地化后的典型位数预留宽度。图片属性与加载占位共用实际宽高比。

## 反例（Incorrect）

```html
<span>111.11</span> 元
<div><img src="plot.webp" alt="本月销售趋势"></div>
<button>查看明细</button>
```

## 正例（Correct）

```html
<style>
  .amount { display: inline-block; min-inline-size: 10ch;
    text-align: end; font-variant-numeric: tabular-nums; }
  .chart { aspect-ratio: 8 / 3; background: #eee; }
  .chart img { display: block; width: 100%; height: auto; }
</style>
<span class="amount">888.88</span> 元
<div class="chart">
  <img src="plot.webp" width="800" height="300" alt="本月销售趋势">
</div>
<button type="button">查看明细</button>
```

## 验证与权衡

- **如何验证**：禁用缓存并限速，观察 Layout Shifts 和明细按钮位置。尝试 111、888、负数与千分位，并在窄屏检查长金额能完整阅读。
- **适用权衡**：确认字体提供等宽数字。未知长度的说明允许自然增高，不能用裁切文本换低 CLS，内联样式按项目 CSP 迁入样式表。
