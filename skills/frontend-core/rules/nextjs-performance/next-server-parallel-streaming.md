---
id: next-server-parallel-streaming
title: 让独立服务端区块并行读取并分段输出
category: nextjs-performance
impact: CRITICAL
impactDescription: 让页面外壳和较快区块先到达，缩短慢查询造成的首字节等待
appliesTo:
  - nextjs
  - react
  - typescript
tags:
  - rsc
  - suspense
  - ttfb
relatedReferences:
  - ../../references/frameworks.md
  - ../../references/performance.md
  - ../../references/async-lifecycle.md
---

# 让独立服务端区块并行读取并分段输出

## 规则说明

在 App Router 中，父组件串行等待所有查询后才返回 JSX，会把最慢的数据放到整个页面的输出路径。先完成共享鉴权，再让独立的异步 Server Component 在各自 Suspense 边界内启动读取。示例的两个查询均按服务端授权范围返回计数，结果只进入本次渲染。

## 反例（Incorrect）

```tsx
export default async function Page() {
  const scope = await requireScope()
  const stock = await readStock(scope)
  const orders = await readOrders(scope)
  return <main>库存 {stock}，订单 {orders}</main>
}
```

## 正例（Correct）

```tsx
import { Suspense } from 'react'
import { requireScope, readStock, readOrders } from './queries'

type Scoped = { scope: Awaited<ReturnType<typeof requireScope>> }
async function Stock({ scope }: Scoped) {
  return <p>库存 {await readStock(scope)}</p>
}
async function Orders({ scope }: Scoped) {
  return <p>订单 {await readOrders(scope)}</p>
}
export default async function Page() {
  const scope = await requireScope()
  return <main>
    <h1>概览</h1>
    <Suspense fallback={<p>读取库存中</p>}><Stock scope={scope} /></Suspense>
    <Suspense fallback={<p>读取订单中</p>}><Orders scope={scope} /></Suspense>
  </main>
}
```

## 验证与权衡

- **如何验证**：生产构建下给订单注入延迟，核对两条服务端查询时间是否重叠，分别记录 TTFB、库存可见和订单可见时间，检查反向代理是否缓冲。
- **适用权衡**：依赖同一事务快照时按一致性要求读取。Suspense 处理等待，失败由错误边界处理，切换路由不保证数据库停止执行，昂贵查询要有超时。
