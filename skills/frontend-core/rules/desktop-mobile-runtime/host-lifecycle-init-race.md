---
id: host-lifecycle-init-race
title: 用代次和清理函数隔离冷启动与恢复初始化
category: desktop-mobile-runtime
impact: CRITICAL
impactDescription: 阻止较慢的冷启动覆盖恢复后的新状态，回收迟到的监听句柄
appliesTo:
  - electron
  - capacitor
  - vanilla-js
tags:
  - resume
  - generation
  - cleanup
relatedReferences:
  - ../../references/async-lifecycle.md
  - ../../references/runtime-boundaries.md
  - ../../references/frameworks.md
---

# 用代次和清理函数隔离冷启动与恢复初始化

## 规则说明

Electron 窗口或 Capacitor WebView 在冷启动读取结束前可能再次激活。每次恢复先作废旧代次，再取消旧读取，并确保离开后才返回的注册句柄也被释放。宿主适配器 onResume 可同步或异步返回单个解绑函数，read 只读取当前账号的快照。

## 反例（Incorrect）

```js
function mount(host, show) {
  const refresh = async () => show(await host.read())
  host.onResume(refresh)
  void refresh()
}
```

## 正例（Correct）

```js
function mount(host, show, report) {
  let generation = 0, disposed = false, current, remove
  function release(fn) {
    Promise.resolve().then(() => fn()).catch(() => console.warn('解绑失败'))
  }
  async function refresh() {
    if (disposed) return
    const mine = ++generation
    current?.abort()
    const task = current = new AbortController()
    const live = () => !disposed && mine === generation && !task.signal.aborted
    try {
      const data = await host.read(task.signal)
      if (live()) show(data)
    } catch (error) {
      if (live()) report(error)
    } finally {
      if (live()) current = undefined
    }
  }
  async function subscribe() {
    try {
      const off = await host.onResume(refresh)
      if (disposed) release(off)
      else remove = off
    } catch (error) {
      if (!disposed) report(error)
    }
  }
  void subscribe()
  void refresh()
  return () => {
    if (disposed) return
    disposed = true
    ++generation
    current?.abort()
    if (remove) release(remove)
  }
}
```

## 验证与权衡

- **如何验证**：挂起首次读取，连续恢复两次，再让冷启动成功或失败，只有最新结果可见。延迟监听注册并提前卸载，验证解绑一次且无后续界面写入。
- **适用权衡**：账号切换时销毁并重建绑定。注册有空窗时由宿主补发当前快照，无法中断的桥调用仍需代次校验。恢复只核实未确认写入，不能自动重放。
