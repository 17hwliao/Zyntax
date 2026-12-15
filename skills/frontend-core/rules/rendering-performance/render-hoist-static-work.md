---
id: render-hoist-static-work
title: 外提静态配置，隔离昂贵的同步计算
category: rendering-performance
impact: LOW
impactDescription: 减少热路径中重复创建的格式化器和固定匹配规则
appliesTo:
  - vanilla-js
  - typescript
tags:
  - intl
  - regex
  - allocation
relatedReferences:
  - ../../references/performance.md
  - ../../references/localization-and-seo.md
---

# 外提静态配置，隔离昂贵的同步计算

## 规则说明

在分配记录显示重复构造相同对象时，把固定地区的格式化器和无状态正则放到模块级。依赖用户输入或租户的昂贵计算按输入版本隔离，不能变成跨请求共享的可变数据。

## 反例（Incorrect）

```js
function label(row) {
  const id = new RegExp('^[A-Z]+$')
  const format = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 1 })
  return id.test(row.code) ? format.format(row.value) : '无效编号'
}
```

## 正例（Correct）

```js
const codePattern = /^[A-Z]+$/
const decimal = new Intl.NumberFormat('zh-CN', { maximumFractionDigits: 1 })
function label(row) {
  return codePattern.test(row.code) ? decimal.format(row.value) : '无效编号'
}
```

## 验证与权衡

- **如何验证**：录制多次刷新时 NumberFormat 构造次数和长任务。同一编号重复调用应得相同结果，覆盖零值、小数与非法输入。
- **适用权衡**：动态语言随 locale 重建，带 g 或 y 的正则会保留位置。低频路径保持就地构造，真正耗时的纯计算再评估分片或 Worker。
