---
id: rerender-split-hooks-context
title: 分开订阅频繁变化的状态和稳定派发函数
category: react-performance
impact: MEDIUM
impactDescription: 让只派发操作的控件避开无关的 Context 广播
appliesTo:
  - react
tags:
  - context
  - reducer
  - hooks
relatedReferences:
  - ../../references/state-and-data.md
  - ../../references/performance.md
---

# 分开订阅频繁变化的状态和稳定派发函数

## 规则说明

若只负责清空选择的按钮也随计数变化重绘，检查它读取了哪个 Context。按读写与变化频率分开提供值，专用 Hook 只读所需通道，避免在通用 Hook 内重新订阅全部值。

## 反例（Incorrect）

```tsx
const Selection = createContext(null)
function Reset() {
  const { dispatch } = useContext(Selection)
  return <button onClick={() => dispatch(0)}>清空</button>
}
function Scope({ children }) {
  const [count, dispatch] = useReducer((_, n) => n, 0)
  return <Selection.Provider value={{ count, dispatch }}>{children}</Selection.Provider>
}
```

## 正例（Correct）

```tsx
import { createContext, useContext, useReducer } from 'react'
import type { ReactNode } from 'react'
const Count = createContext(0)
const Dispatch = createContext<((n: number) => void) | null>(null)
function Scope({ children }: { children: ReactNode }) {
  const [count, dispatch] = useReducer((_: number, n: number) => n, 0)
  return <Dispatch.Provider value={dispatch}>
    <Count.Provider value={count}>{children}</Count.Provider>
  </Dispatch.Provider>
}
function useSetCount() {
  const set = useContext(Dispatch)
  if (!set) throw Error('缺少 Scope')
  return set
}
function Reset() {
  const set = useSetCount()
  return <button type="button" onClick={() => set(0)}>清空</button>
}
function Total() { return <span>{useContext(Count)}</span> }
```

## 验证与权衡

- **如何验证**：在同一 Scope 内用派发函数交替设置 1 和 2，核对 Total 更新而 Reset 没有因 Context 改变提交，再点击清空。
- **适用权衡**：拆分只隔离广播，父级重建 children 仍可触发渲染。所有消费者都要同时读取两个值时保留单一上下文。
