---
id: render-avoid-repeated-iteration
title: 为重复关联建索引并只排序一次
category: rendering-performance
impact: LOW-MEDIUM
impactDescription: 将每行全表查找改成一次建表后按键读取
appliesTo:
  - vanilla-js
  - typescript
  - react
tags:
  - map
  - set
  - sorting
relatedReferences:
  - ../../references/performance.md
  - ../../references/state-and-data.md
---

# 为重复关联建索引并只排序一次

## 规则说明

当渲染火焰图里反复出现 find、includes 和排序时，按本次数据快照建立索引。先确认 ID 唯一且类型一致，把与行无关的排序移出循环。

## 反例（Incorrect）

```js
function rows(items, users, pinned) {
  return items.map(item => ({
    name: users.find(u => u.id === item.owner)?.name,
    pinned: pinned.includes(item.id),
    first: [...items].sort((a, b) => a.rank - b.rank)[0].id === item.id
  }))
}
```

## 正例（Correct）

```js
function rows(items, users, pinned) {
  const names = new Map(users.map(u => [u.id, u.name]))
  const selected = new Set(pinned)
  const sorted = [...items].sort((a, b) => a.rank - b.rank)
  return items.map(item => ({
    name: names.get(item.owner),
    pinned: selected.has(item.id),
    first: sorted[0].id === item.id
  }))
}
```

## 验证与权衡

- **如何验证**：分别用空数组、并列排名和缺失用户对比输出。对真实规模重复采样，比较总耗时和临时对象内存。
- **适用权衡**：仅取最小值时可直接线性扫描。重复键下 Map 默认后者覆盖，find 取首个，需先约定冲突策略。少量单次查找不必建表。
