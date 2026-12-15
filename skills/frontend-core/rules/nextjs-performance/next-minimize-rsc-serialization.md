---
id: next-minimize-rsc-serialization
title: 跨服务端与客户端边界只传视图字段
category: nextjs-performance
impact: HIGH
impactDescription: 缩小 RSC 载荷，避免无关字段进入浏览器
appliesTo:
  - nextjs
  - react
  - typescript
tags:
  - rsc
  - dto
  - serialization
relatedReferences:
  - ../../references/frameworks.md
  - ../../references/security-and-permissions.md
  - ../../references/performance.md
---

# 跨服务端与客户端边界只传视图字段

## 规则说明

Client Component 即使只读取一个属性，传入的可序列化对象仍可能整体进入响应。鉴权后在服务端显式投影，尽量在查询阶段就限制字段，客户端只保留交互所需的数据。

## 反例（Incorrect）

```tsx
import Picker from './Picker'
export default async function Page() {
  const rows = await listAllowedProducts()
  return <Picker products={rows} />
}
```

## 正例（Correct）

```tsx
// page.tsx
import Picker from './Picker'
import { listAllowedProducts } from './queries'
export default async function Page() {
  const rows = await listAllowedProducts()
  const options = rows.map(({ id, name }) => ({ id, name }))
  return <Picker products={options} />
}

```

```tsx
// Picker.tsx
'use client'
export default function Picker({ products }: {
  products: Array<{ id: string, name: string }>
}) {
  return <select aria-label="商品">{products.map(p =>
    <option key={p.id} value={p.id}>{p.name}</option>)}</select>
}
```

## 验证与权衡

- **如何验证**：在测试记录的非展示字段放入唯一标记，检查首屏 HTML 和导航 RSC 响应不含该标记，比较相同记录数的传输字节和选择行为。
- **适用权衡**：类型断言与 Pick 不会在运行时删字段。纯展示区域留在服务端，后续操作仍须重新授权，避免为减小几个字节增加一次往返。
