---
id: bundle-defer-third-party
title: 在获得同意且首屏就绪后再启动分析脚本
category: react-performance
impact: HIGH
impactDescription: 减少非关键脚本争抢主线程，分析服务中断时主流程仍可用
appliesTo:
  - react
tags:
  - analytics
  - consent
  - third-party
relatedReferences:
  - ../../references/performance.md
  - ../../references/security-and-permissions.md
  - ../../references/async-lifecycle.md
---

# 在获得同意且首屏就绪后再启动分析脚本

## 规则说明

先查明长任务是否来自可选分析 SDK。仅在已获同意且关键内容就绪时排队，选择导入无副作用、启动同步返回解绑函数的适配器。撤销同意时撤销定时器与订阅，脚本失败只影响观测。

## 反例（Incorrect）

```tsx
import { start } from './analytics'
start()
export function App() { return <main>订单</main> }
```

## 正例（Correct）

```tsx
import { useEffect } from 'react'
function Analytics({ consent, ready }: { consent: boolean, ready: boolean }) {
  useEffect(() => {
    if (!consent || !ready) return
    let active = true
    let stop = () => {}
    const timer = setTimeout(async () => {
      try {
        const sdk = await import('./analytics')
        if (active) stop = sdk.start({ collectInput: false })
      } catch {
        if (active) console.warn('分析服务暂不可用')
      }
    }, 500)
    return () => { active = false; clearTimeout(timer); stop() }
  }, [consent, ready])
  return null
}
```

## 验证与权衡

- **如何验证**：比较冷启动 Performance 长任务与首屏时间。拒绝授权时无分析请求，导入期间撤销不启动，拦截脚本后仍能提交表单。
- **适用权衡**：定时器不保证主线程空闲。必要的审计不能依赖可丢失的客户端分析，延迟也不能替代 CSP 或数据最小化。
