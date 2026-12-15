---
id: comp-decouple-host-variants
title: 把平台能力适配留在宿主外壳
category: component-composition
impact: MEDIUM
impactDescription: 同一套业务判断可在桌面、移动与嵌入环境复用
appliesTo:
  - react
  - typescript
  - electron
  - capacitor
tags:
  - adapter
  - host
  - capabilities
relatedReferences:
  - ../../references/runtime-boundaries.md
  - ../../references/security-and-permissions.md
---

# 把平台能力适配留在宿主外壳

## 规则说明

当组件内部开始判断运行平台来决定能否展示操作时，平台名称很容易被误当成能力或权限。由宿主入口提供窄接口或显式缺省，核心只判断业务状态与可用能力。

## 反例（Incorrect）

```tsx
function Order({ id, paid, platform }) {
  return paid && platform === 'electron'
    ? <button onClick={() => window.desktop.preview(id)}>查看凭据</button>
    : null
}
```

## 正例（Correct）

```tsx
type OrderData = { id: string, paid: boolean }
type Preview = (id: string) => void
function Order({ data, preview }: { data: OrderData, preview?: Preview }) {
  if (!data.paid) return <p>待支付</p>
  if (!preview) return <p>当前环境不支持预览</p>
  return <button type="button" onClick={() => preview(data.id)}>查看凭据</button>
}
function Shell({ data, panel }: { data: OrderData, panel?: { open: Preview } }) {
  if (!panel) return <Order data={data} />
  return <Order data={data} preview={id => panel.open(id)} />
}
```

## 验证与权衡

- **如何验证**：同一订单分别注入桌面面板、移动页内面板和空能力。未支付时点击路径不可用，已支付时只传当前订单 ID。
- **适用权衡**：单纯的响应式间距用 CSS 即可。示例只同步打开面板，异步取凭据由面板按身份取消，宿主和服务端独立校验访问范围。
