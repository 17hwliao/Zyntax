---
id: comp-lift-state-explicit-slots
title: 按共享范围放置状态并用插槽传递界面
category: component-composition
impact: MEDIUM
impactDescription: 缩短参数传递链，避免局部输入牵动无关区域
appliesTo:
  - react
tags:
  - children
  - slots
  - state
relatedReferences:
  - ../../references/state-and-data.md
  - ../../references/frameworks.md
---

# 按共享范围放置状态并用插槽传递界面

## 规则说明

两个兄弟需要同一筛选条件时，把它提升到最近的共同父级。中间布局只接收具名插槽和 children，独有的展开状态留在消费端。

## 反例（Incorrect）

```tsx
function Frame({ query, setQuery, items, expanded, toggle }) {
  return <main><Search query={query} setQuery={setQuery} />
    <Results query={query} items={items} expanded={expanded} toggle={toggle} /></main>
}
```

## 正例（Correct）

```tsx
import { useState } from 'react'
import type { ReactNode } from 'react'
type Items = { items: string[] }
function Frame({ tools, children }: { tools: ReactNode, children: ReactNode }) {
  return <main><header>{tools}</header>{children}</main>
}
function Results({ items }: Items) {
  const [all, setAll] = useState(false)
  return <><button type="button" aria-pressed={all}
    onClick={() => setAll(x => !x)}>显示全部</button>
    <p>{items.slice(0, all ? items.length : 5).join('、')}</p></>
}
function Directory({ items }: Items) {
  const [q, setQ] = useState('')
  return <Frame tools={<input aria-label="搜索" value={q}
    onChange={e => setQ(e.target.value)} />}>
    <Results items={items.filter(x => x.includes(q))} />
  </Frame>
}
```

## 验证与权衡

- **如何验证**：输入筛选词后切换显示全部，确认筛选保持、输入不重挂载。检查 Frame 的参数中没有业务回调。
- **适用权衡**：若筛选需要刷新恢复，以路由为权威来源。若同级摘要也依赖展开状态，再把它提升一级。
