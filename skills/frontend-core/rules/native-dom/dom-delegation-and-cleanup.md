---
id: dom-delegation-and-cleanup
title: 把动态行事件和可取消刷新绑定到同一容器生命周期
category: native-dom
impact: HIGH
impactDescription: 避免重复监听与过期请求在切页后更新控制台
appliesTo:
  - vanilla-js
  - html
tags:
  - delegation
  - abort-controller
  - refresh
relatedReferences:
  - ../../references/async-lifecycle.md
  - ../../references/security-and-permissions.md
---

# 把动态行事件和可取消刷新绑定到同一容器生命周期

## 规则说明

动态表格重新渲染时，逐个按钮绑定容易重复注册或遗漏新行。对稳定容器只绑定一次，判断事件归属，每次手动刷新都取消上一轮，并在卸载时释放请求和监听。

## 反例（Incorrect）

```js
function bind(list, output) {
  for (const b of list.querySelectorAll('button[data-id]')) {
    b.addEventListener('click', async () => {
      output.textContent = await fetch('/status?id=' + b.dataset.id).then(r => r.text())
    })
  }
}
```

## 正例（Correct）

```js
function mount(list, output) {
  const owner = new AbortController()
  let current
  list.addEventListener('click', async e => {
    const b = e.target instanceof Element && e.target.closest('button[data-id]')
    if (!b || b.closest('[data-console]') !== list || b.disabled) return
    const id = b.dataset.id
    if (!id) return
    current?.abort()
    const task = current = new AbortController()
    function finish(message) {
      if (current !== task || task.signal.aborted || !output.isConnected) return
      const sameRow = list.contains(b) && b.dataset.id === id
      output.textContent = sameRow ? message : '列表已更新，请重新选择'
    }
    output.textContent = '读取中'
    try {
      const r = await fetch('/status?' + new URLSearchParams({ id }), { signal: task.signal })
      if (!r.ok) throw Error(String(r.status))
      const text = await r.text()
      finish(text)
    } catch {
      finish('读取失败，请重试')
    } finally {
      if (current === task) current = undefined
    }
  }, { signal: owner.signal })
  return () => { owner.abort(); current?.abort(); current = undefined }
}
```

## 验证与权衡

- **如何验证**：在 data-console 容器动态插入带图标的按钮。快速点击两行并乱序返回，检查每次仅发一条请求。请求中删除或复用按钮，结果区应退出等待并提示重新选择。销毁再挂载，旧错误不能覆盖新界面。
- **适用权衡**：示例共享一个结果区，换数据集时重建绑定并重置提示。多行独立刷新按 ID 保存控制器，轮询还需可见性判断、错误退避与停止条件。
