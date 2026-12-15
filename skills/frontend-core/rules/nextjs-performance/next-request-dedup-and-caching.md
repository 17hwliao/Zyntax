---
id: next-request-dedup-and-caching
title: 在同一次服务端渲染中按查询身份去重
category: nextjs-performance
impact: MEDIUM-HIGH
impactDescription: 合并同一权限范围的重复读取，同时隔离租户和用户
appliesTo:
  - nextjs
  - react
  - typescript
tags:
  - cache
  - identity
  - dedup
relatedReferences:
  - ../../references/state-and-data.md
  - ../../references/security-and-permissions.md
  - ../../references/frameworks.md
---

# 在同一次服务端渲染中按查询身份去重

## 规则说明

在 Server Components 中，用模块级 `React.cache` 包装重复的只读查询，并让调用者共享同一个包装函数。把服务端确认的租户、用户、权限版本和资源 ID 作为独立的原始值参数传入，避免新对象破坏命中。React 的请求级复用不提供跨请求持久缓存。

## 反例（Incorrect）

```tsx
import { cache } from 'react'
async function Title({ scope, id }) {
  const load = cache(readAllowedArticle)
  return <h1>{(await load({ scope, id })).title}</h1>
}
```

## 正例（Correct）

```tsx
import { cache } from 'react'
import { requireScope, readAllowedArticle } from './queries'
const load = cache((tenant: string, user: string, policy: string, id: string) =>
  readAllowedArticle({ tenant, user, policy, id }))

async function article(id: string) {
  const s = await requireScope()
  return load(s.tenant, s.user, s.policyVersion, id)
}
export async function Title({ id }: { id: string }) {
  return <h1>{(await article(id)).title}</h1>
}
export async function Summary({ id }: { id: string }) {
  return <p>{(await article(id)).summary}</p>
}
```

## 验证与权衡

- **如何验证**：同页挂载两个组件，按请求 ID 记录底层查询次数。同范围同 ID 应只查一次，替换用户、租户或权限版本必须重新授权且不复用旧值。
- **适用权衡**：先确认框架是否已去重。错误也可能在本次渲染中复用，写操作不能套用读取缓存，持久缓存还需失效与权限撤销机制。
