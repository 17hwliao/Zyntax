---
id: host-ipc-batch-and-backpressure
title: 为高频桥接事件设置批量上限与背压
category: desktop-mobile-runtime
impact: HIGH
impactDescription: 限制在途桥调用和积压量，降低突发采样对界面线程的占用
appliesTo:
  - electron
  - capacitor
  - vanilla-js
tags:
  - ipc
  - bridge
  - backpressure
relatedReferences:
  - ../../references/runtime-boundaries.md
  - ../../references/performance.md
  - ../../references/async-lifecycle.md
---

# 为高频桥接事件设置批量上限与背压

## 规则说明

先测 Electron IPC 或 Capacitor Bridge 的事件速率、载荷和确认延迟。对可丢弃的数值采样，在发送端限量聚合，每次只允许一个未确认批次，队满丢最旧项并计数。适配器 send 在宿主处理完成后兑现，卸载时忽略迟到确认。

## 反例（Incorrect）

```js
function bind(source, bridge) {
  source.addEventListener('sample', e => bridge.send([e.detail]))
}
```

## 正例（Correct）

```js
function bind(source, bridge, report) {
  const owner = new AbortController()
  const { signal } = owner
  const queue = []
  let timer, busy = false, dropped = 0
  function schedule() {
    if (!signal.aborted && !busy && timer === undefined && queue.length)
      timer = setTimeout(flush, 50)
  }
  async function flush() {
    timer = undefined
    if (signal.aborted) return
    busy = true
    const batch = queue.splice(0, 32)
    try {
      await bridge.send(batch)
    } catch {
      if (!signal.aborted) { dropped += batch.length; report(dropped) }
    } finally {
      if (!signal.aborted) { busy = false; schedule() }
    }
  }
  source.addEventListener('sample', e => {
    if (!Number.isFinite(e.detail)) return
    if (queue.length === 128) { queue.shift(); dropped++ }
    queue.push(e.detail)
    schedule()
  }, { signal })
  return () => {
    owner.abort()
    clearTimeout(timer)
    queue.length = 0
    return dropped
  }
}
```

## 验证与权衡

- **如何验证**：注入每秒千次采样并延迟确认，记录峰值在途数、队列长度、丢弃数和输入延迟。销毁后再兑现 Promise，确认没有新批次。
- **适用权衡**：批量参数按延迟预算实测。宿主校验来源与载荷，确认挂起时告警并核实对端状态。交易和保存不可丢弃，需要持久队列、幂等与确认。
