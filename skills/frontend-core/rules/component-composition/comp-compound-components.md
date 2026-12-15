---
id: comp-compound-components
title: 用复合组件限定同一面板的共享状态
category: component-composition
impact: HIGH
impactDescription: 允许局部调整工具栏和内容，隔离同时挂载的多个面板
appliesTo:
  - react
tags:
  - compound-components
  - context
  - slots
relatedReferences:
  - ../../references/frameworks.md
  - ../../references/state-and-data.md
  - ../../references/accessibility-and-input.md
---

# 用复合组件限定同一面板的共享状态

## 规则说明

当调用方需要重排标题、工具栏和正文时，固定模板容易积累布局开关。让每个 Root 独占 Context，子组件从最近的边界读取状态，缺失边界时明确报错。

## 反例（Incorrect）

```tsx
function Panel({ title, body, toolbarFirst, collapsed, toggle }) {
  const action = <button onClick={toggle}>切换</button>
  return <section>{toolbarFirst && action}<h2>{title}</h2>
    {!toolbarFirst && action}{!collapsed && body}</section>
}
```

## 正例（Correct）

```tsx
import { createContext, useContext, useId, useState } from 'react'
import type { Dispatch, ReactNode, SetStateAction } from 'react'
type PanelState = { id: string, open: boolean, setOpen: Dispatch<SetStateAction<boolean>> }
type Slot = { children: ReactNode }
const Local = createContext<PanelState | null>(null)
function usePanel() {
  const panel = useContext(Local)
  if (!panel) throw Error('面板子项需要 Root')
  return panel
}
function Root({ children }: Slot) {
  const id = useId()
  const [open, setOpen] = useState(true)
  return <Local.Provider value={{ id, open, setOpen }}>
    <section>{children}</section>
  </Local.Provider>
}
function Header({ children }: Slot) { return <h2>{children}</h2> }
function Toolbar() {
  const { id, open, setOpen } = usePanel()
  return <button type="button" aria-controls={id} aria-expanded={open}
    onClick={() => setOpen(x => !x)}>切换详情</button>
}
function Content({ children }: Slot) {
  const { id, open } = usePanel()
  return <div id={id} hidden={!open}>{children}</div>
}
const details = <Root><Header>订单</Header><Toolbar /><Content>已收货</Content></Root>
```

## 验证与权衡

- **如何验证**：并排渲染两个 Root，调换其中一个工具栏的位置。用空格折叠时只有本组正文隐藏，aria-controls 指向唯一目标。
- **适用权衡**：每组约定一个 Content。固定的标题和正文用普通参数即可，跨面板的互斥展开需在共同父级协调。
