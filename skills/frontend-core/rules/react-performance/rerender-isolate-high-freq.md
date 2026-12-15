---
id: rerender-isolate-high-freq
title: 把播放进度订阅放到实际显示进度的叶节点
category: react-performance
impact: MEDIUM
impactDescription: 让高频更新只触发局部提交，减少列表重复渲染
appliesTo:
  - react
tags:
  - profiler
  - subscription
  - audio
relatedReferences:
  - ../../references/performance.md
  - ../../references/async-lifecycle.md
---

# 把播放进度订阅放到实际显示进度的叶节点

## 规则说明

当 Profiler 显示整页跟随播放进度提交时，先找真正读取时间的节点。把状态与事件绑定一起下沉，切换媒体对象时释放旧监听。

## 反例（Incorrect）

```tsx
function Player({ audio, tracks }) {
  const [time, setTime] = useState(0)
  useEffect(() => {
    const tick = () => setTime(audio.currentTime)
    audio.addEventListener('timeupdate', tick)
    return () => audio.removeEventListener('timeupdate', tick)
  }, [audio])
  return <><Playlist tracks={tracks} /><span>{time}</span></>
}
```

## 正例（Correct）

```tsx
import { useSyncExternalStore, useCallback } from 'react'
type AudioProps = { audio: HTMLAudioElement }
function Clock({ audio }: AudioProps) {
  const subscribe = useCallback((notify: () => void) => {
    audio.addEventListener('timeupdate', notify)
    return () => audio.removeEventListener('timeupdate', notify)
  }, [audio])
  const seconds = useSyncExternalStore(subscribe,
    () => Math.floor(audio.currentTime), () => 0)
  return <span>{seconds} 秒</span>
}
function Player({ audio, tracks }: AudioProps & { tracks: string[] }) {
  return <><Playlist tracks={tracks} /><Clock audio={audio} /></>
}
```

## 验证与权衡

- **如何验证**：固定曲目列表播放 30 秒，比较 Playlist 的提交次数。替换 audio 后触发旧对象的事件，显示值应只来自当前对象。
- **适用权衡**：按秒展示才可取整。多个控件需要连续同步时共用稳定快照，单个低频按钮保留本地状态即可。
