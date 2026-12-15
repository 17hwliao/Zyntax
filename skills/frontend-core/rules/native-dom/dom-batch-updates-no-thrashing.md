---
id: dom-batch-updates-no-thrashing
title: 分离布局读写并批量挂载新节点
category: native-dom
impact: HIGH
impactDescription: 减少批量更新过程中的强制同步布局
appliesTo:
  - vanilla-js
  - html
tags:
  - layout
  - fragment
  - reflow
relatedReferences:
  - ../../references/performance.md
  - ../../references/accessibility-and-input.md
---

# 分离布局读写并批量挂载新节点

## 规则说明

当 Performance 显示循环中读取几何尺寸持续触发布局，先收集本轮需要的尺寸，再统一提交写入。新增节点可离线构造后用 DocumentFragment 一次追加，现有交互节点保持原位。

## 反例（Incorrect）

```js
function append(list, labels) {
  for (const label of labels) {
    const row = document.createElement('li')
    row.style.width = list.clientWidth + 'px'
    row.textContent = label
    list.append(row)
  }
}
```

## 正例（Correct）

```js
function append(list, labels) {
  const width = list.clientWidth
  const fragment = document.createDocumentFragment()
  for (const label of labels) {
    const row = document.createElement('li')
    row.style.boxSizing = 'border-box'
    row.style.width = width + 'px'
    row.textContent = label
    fragment.append(row)
  }
  list.append(fragment)
}
```

## 验证与权衡

- **如何验证**：相同容器追加一千行，比较强制布局事件次数和最长任务，检查滚动条出现后宽度及当前焦点。
- **适用权衡**：仅当需要固定初始宽度且容器无额外内边距时才量宽。自适应布局优先交给 CSS，Fragment 不能减少最终 DOM 数量。
