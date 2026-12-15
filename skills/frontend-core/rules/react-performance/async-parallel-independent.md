---
id: async-parallel-independent
title: 并行读取独立资源，按查询身份提交结果
category: react-performance
impact: CRITICAL
impactDescription: 让两个独立请求的等待时间接近较慢的一项，避免旧结果覆盖新视图
appliesTo:
  - react
  - typescript
tags:
  - waterfall
  - abort-signal
  - race
relatedReferences:
  - ../../references/async-lifecycle.md
  - ../../references/api-contract.md
  - ../../references/performance.md
---

# 并行读取独立资源，按查询身份提交结果

## 规则说明

确认鉴权和查询范围后，同屏互不依赖的读取应同时发起。整屏必须一致时用 `Promise.all`，首个失败不会自动取消其他任务，需主动中止。允许局部失败时用 `Promise.allSettled`，区分失败与真实空值，按账号、租户、筛选等组成的完整查询键切换视图。

## 反例（Incorrect）

```tsx
function Stats({ query }) {
  const [data, setData] = useState(null)
  useEffect(() => {
    async function load() {
      const a = await fetch('/orders?' + query).then(r => r.json())
      const b = await fetch('/sales?' + query).then(r => r.json())
      setData([a, b])
    }
    void load()
  }, [query])
  return <pre>{JSON.stringify(data)}</pre>
}
```

## 正例（Correct）

```tsx
import { useEffect, useState } from 'react'

async function count(path: string, signal: AbortSignal) {
  const r = await fetch(path, { signal })
  if (!r.ok) throw Error(String(r.status))
  const n = await r.json()
  if (!Number.isSafeInteger(n) || n < 0) throw Error('无效计数')
  return String(n)
}
function Stats({ query }: { query: string }) {
  return <Counts key={query} query={query} />
}
function Counts({ query }: { query: string }) {
  const [labels, setLabels] = useState<string[] | null>(null)
  useEffect(() => {
    const request = new AbortController()
    const { signal } = request
    const jobs = ['/orders?', '/sales?'].map(url => count(url + query, signal))
    void Promise.allSettled(jobs).then(results => {
      if (signal.aborted) return
      setLabels(results.map(r => r.status === 'fulfilled' ? r.value : '读取失败'))
    })
    return () => request.abort()
  }, [query])
  return labels ? <p>订单 {labels[0]}，销售 {labels[1]}</p> : <p>加载中</p>
}
```

## 验证与权衡

- **如何验证**：在 Network 对比两条请求的开始时间。让 A 慢于 B，切换后再让 A 失败，B 的加载与结果应保持独立。模拟一项 500、另一项返回 0。
- **适用权衡**：先拿 ID 再查详情的依赖链需保留顺序。大批量读取限制并发，取消等待也不能推断写入已回滚。
