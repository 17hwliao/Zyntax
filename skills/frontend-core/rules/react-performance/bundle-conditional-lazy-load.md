---
id: bundle-conditional-lazy-load
title: 只在打开面板时加载重模块并丢弃过期结果
category: react-performance
impact: CRITICAL
impactDescription: 将低频编辑器移出初始下载和解析路径，关闭后不再回写
appliesTo:
  - react
  - typescript
tags:
  - dynamic-import
  - bundle
  - cleanup
relatedReferences:
  - ../../references/performance.md
  - ../../references/async-lifecycle.md
---

# 只在打开面板时加载重模块并丢弃过期结果

## 规则说明

用构建分析确认编辑器占用首包且默认关闭。纯组件可在模块顶层声明 `React.lazy`，按条件挂载并提供 Suspense 和错误边界。需要手动导入时，按文档身份挂载，清理标记同时约束成功与失败，动态导入本身仍可能完成。

## 反例（Incorrect）

```tsx
import Editor from './Editor'
function Panel({ open, docId }) {
  return open ? <Editor docId={docId} /> : null
}
```

## 正例（Correct）

```tsx
import { useEffect, useState } from 'react'
type EditorModule = typeof import('./Editor')
function Panel({ open, docId }: { open: boolean, docId: string }) {
  return open ? <Deferred key={docId} docId={docId} /> : null
}
function Deferred({ docId }: { docId: string }) {
  const [module, setModule] = useState<EditorModule | null>(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    let cancelled = false
    import('./Editor').then(
      value => { if (!cancelled) setModule(value) },
      () => { if (!cancelled) setFailed(true) }
    )
    return () => { cancelled = true }
  }, [])
  if (failed) return <p role="alert">加载失败，请关闭后重试</p>
  if (!module) return <p role="status">加载编辑器中</p>
  const Editor = module.default
  return <Editor docId={docId} />
}
```

## 验证与权衡

- **如何验证**：冷启动检查初始 chunk，限速后执行打开 A、关闭、打开 B，分别延迟或阻断模块响应，旧面板不得改变 B 的提示。
- **适用权衡**：首屏必用模块拆分后可能增加瀑布。测首次打开延迟，并检查其他静态引用是否把模块带回首包。
