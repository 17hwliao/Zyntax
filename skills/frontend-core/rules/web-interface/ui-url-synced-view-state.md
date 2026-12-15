---
id: ui-url-synced-view-state
title: 从 URL 恢复可分享的视图状态
category: web-interface
impact: MEDIUM
impactDescription: 让刷新、链接分享和前进后退得到一致的分页与筛选结果
appliesTo:
  - vanilla-js
  - html
tags:
  - url
  - history
  - pagination
relatedReferences:
  - ../../references/state-and-data.md
  - ../../references/async-lifecycle.md
  - ../../references/security-and-permissions.md
---

# 从 URL 恢复可分享的视图状态

## 规则说明

可分享的标签与分页以地址为准，读取时按白名单和实际页数校正。明确切换写入历史，连续输入可替换当前项，回退时只读取。示例用于无框架页面，每个标签切换都回到第一页。

## 反例（Incorrect）

```js
let page = 1
next.onclick = () => { label.textContent = String(++page) }
tabs.onchange = () => { page = 1 }
```

## 正例（Correct）

```js
function mountView(tabs, next, pageCounts, render) {
  const control = new AbortController()
  const { signal } = control
  function read() {
    const p = new URL(location.href).searchParams
    const tab = p.get('tab') === 'done' ? 'done' : 'all'
    const n = Number(p.get('page'))
    const max = Math.max(1, pageCounts[tab])
    return { tab, page: Number.isSafeInteger(n) && n > 0 && n <= max ? n : 1, max }
  }
  function sync() {
    const { tab, page, max } = read()
    tabs.value = tab
    next.disabled = page >= max
    render(tab, page)
  }
  function go(tab, page) {
    const url = new URL(location.href)
    url.searchParams.set('tab', tab)
    url.searchParams.set('page', String(page))
    history.pushState(null, '', url)
    sync()
  }
  tabs.addEventListener('change', () => go(tabs.value, 1), { signal })
  next.addEventListener('click', () => {
    const { tab, page, max } = read()
    if (page < max) go(tab, page + 1)
  }, { signal })
  window.addEventListener('popstate', sync, { signal })
  sync()
  return () => control.abort()
}
```

## 验证与权衡

- **如何验证**：从非法标签和负页码进入，切换标签、翻页、刷新并回退，检查视图与地址及其他查询参数。卸载后回退不应再渲染。
- **适用权衡**：render 只做同步安全渲染。远端读取按完整身份取消，框架项目用路由 API，私密草稿和凭据不得写入 URL。
