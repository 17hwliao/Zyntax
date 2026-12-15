---
id: comp-avoid-boolean-props
title: 用显式变体排除互斥的布尔组合
category: component-composition
impact: CRITICAL
impactDescription: 在类型检查时拦截只读模式仍能提交等矛盾配置
appliesTo:
  - react
  - typescript
tags:
  - variants
  - props
  - types
relatedReferences:
  - ../../references/frameworks.md
  - ../../references/forms-and-validation.md
---

# 用显式变体排除互斥的布尔组合

## 规则说明

当多个开关共同决定编辑权限、操作按钮和输入状态时，独立布尔值允许表达互相冲突的意图。用可辨识联合列出合法变体，每个变体只接收需要的能力，通用外壳通过组合复用。

## 反例（Incorrect）

```tsx
function Note({ text, readOnly, editing, showApply, apply }) {
  return <section>
    {editing ? <input readOnly={readOnly} defaultValue={text} /> : text}
    {showApply && <button onClick={apply}>应用</button>}
  </section>
}
```

## 正例（Correct）

```tsx
type Props =
  | { mode: 'view', text: string }
  | { mode: 'edit', text: string, change: (v: string) => void, apply: () => void }
function Note(p: Props) {
  return <section>{p.mode === 'view' ? <p>{p.text}</p> : <>
    <input aria-label="备注" value={p.text} onChange={e => p.change(e.target.value)} />
    <button type="button" onClick={p.apply}>应用草稿</button>
  </>}</section>
}
```

## 验证与权衡

- **如何验证**：给编辑变体漏传 change 应触发类型错误。键盘遍历只读变体，确认无提交入口，切换时按草稿归属处理未保存内容。
- **适用权衡**：单一 disabled 无需变体体系。这里应用的是本地草稿，若写到服务端仍需权限、幂等与确认结果。
