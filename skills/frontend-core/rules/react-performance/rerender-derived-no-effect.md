---
id: rerender-derived-no-effect
title: 在渲染期从当前输入推导显示值
category: react-performance
impact: MEDIUM
impactDescription: 消除同步派生状态造成的额外提交和旧值闪现
appliesTo:
  - react
tags:
  - derived-state
  - effect
  - filter
relatedReferences:
  - ../../references/state-and-data.md
  - ../../references/performance.md
---

# 在渲染期从当前输入推导显示值

## 规则说明

当过滤结果完全由当前列表与查询决定时，复制到 state 会产生两个更新时间。渲染时直接计算，保留唯一可写来源，只有实测计算昂贵且输入稳定时才考虑缓存。

## 反例（Incorrect）

```tsx
function Names({ items, query }) {
  const [visible, setVisible] = useState([])
  useEffect(() => {
    setVisible(items.filter(name => name.includes(query)))
  }, [items, query])
  return <p>{visible.join('、')}</p>
}
```

## 正例（Correct）

```tsx
function Names({ items, query }: { items: string[], query: string }) {
  const visible = items.filter(name => name.includes(query))
  return <p>{visible.length ? visible.join('、') : '无匹配项'}</p>
}
```

## 验证与权衡

- **如何验证**：连续替换数据和筛选词，在 Profiler 中查看一次输入是否仍有 effect 引发的第二次提交，清空查询应立刻还原。
- **适用权衡**：网络订阅和外部控件同步仍需生命周期管理。用户可独立编辑的草稿有自己的身份，不能随查询刷新覆盖。
