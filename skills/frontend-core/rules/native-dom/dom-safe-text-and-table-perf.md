---
id: dom-safe-text-and-table-perf
title: 按行增量更新纯文本并保留键盘焦点
category: native-dom
impact: MEDIUM
impactDescription: 避免不可信内容被解析为标签，刷新时保持焦点和输入
appliesTo:
  - vanilla-js
  - html
tags:
  - table
  - textcontent
  - focus
relatedReferences:
  - ../../references/security-and-permissions.md
  - ../../references/accessibility-and-input.md
  - ../../references/performance.md
---

# 按行增量更新纯文本并保留键盘焦点

## 规则说明

频繁整体替换表体会销毁焦点、选区和未提交的输入。按稳定业务 ID 更新变化的文本单元格，交互控件保持原节点。此处处理已核对查询身份和版本的增量包，缺失行不代表删除。

## 反例（Incorrect）

```js
function refresh(body, items) {
  body.innerHTML = items.map(x =>
    '<tr><td>' + x.name + '</td><td><input></td></tr>').join('')
}
```

## 正例（Correct）

```js
function createTable(body) {
  const rows = new Map()
  return function patch(changes) {
    const focused = document.activeElement
    for (const { id, name } of changes) {
      if (typeof id !== 'string' || typeof name !== 'string') continue
      if (!rows.has(id)) {
        const row = body.insertRow()
        const label = row.insertCell()
        const input = document.createElement('input')
        input.setAttribute('aria-label', '备注 ' + id)
        row.insertCell().append(input)
        rows.set(id, label)
      }
      const cell = rows.get(id)
      if (cell.textContent !== name) cell.textContent = name
    }
    return focused === document.activeElement
  }
}
```

## 验证与权衡

- **如何验证**：从空 tbody 初始化，在第二行备注中选中文字，刷新该行名称为含尖括号的文本，核对返回 true、选区不变、没有新增标签节点。
- **适用权衡**：仅供当前表体独占使用。删除行时同步删除索引，焦点在被删行时移到相邻可用控件。多租户切换需清空旧表体和索引，不能复用草稿。
