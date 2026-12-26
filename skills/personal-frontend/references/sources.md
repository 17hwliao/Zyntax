# 来源、适用性与取舍

本文件记录个人视觉方向和本地实现的来源与边界。本 Skill 保持本地自足，不打包外部脚本、素材或运行依赖。

## 个人偏好与已知证据

早期用户比较同一专注工作台的两份本地 HTML，明确偏好 B 的黑白简约界面。其信息层级、对齐与局部状态方法保留；2026-11-28 用户随后明确将博客的黑红 Neon、内部 UI 与转场确立为今后前端设计的首要默认方向，替代原白底青绿的默认外观。

这是一项明确的个人视觉偏好，不是转化率实验、可用性研究或生产可靠性证明。B 使用演示数据；它没有真实后端。其视觉与菜单/模拟按钮的浏览器核对不能证明真实打卡、权限或保存已验证。

上述偏好是历史来源。2026-12-26 用户进一步确立了**造型语法与业务色彩解耦**原则：个人新界面默认采用轻波普漫画志（Pop Editorial / Manga Zine）造型骨架——画布与高可读内容卡分层、清晰墨线描边、硬边平涂与克制硬偏移按压感、贴纸/像素点缀且无毛玻璃与荧光辉光，参考 [tokens-pop-zine.css](../assets/tokens-pop-zine.css)；但**明暗与配色必须随业务场景决策**，绝不把明黄撞色或黑红 Neon 锁死为全局配色。`assets/tokens.css` 和 `assets/starter/` 保留为显式点名时的可选 Neon 示例；通用工程边界由 `frontend-core` 维护。

## 博客 UI 与动效参考

2026-11-28 用户指定 [17hwliao/17hwliao-blog](https://github.com/17hwliao/17hwliao-blog) 的页面风格、内部 UI 与动效作为后续个人前端设计的根本方向，默认配置为 dark / neon / red，优先采用其像素轮廓、Bento 层级与网格转场语言。源码核对固定在提交 `24813d93da2670ddd84b8f5533f2ef3f7f7fcc13`，与查阅时远端 HEAD 一致：

- [首页编排](https://github.com/17hwliao/17hwliao-blog/blob/24813d93da2670ddd84b8f5533f2ef3f7f7fcc13/src/app/%28home%29/page.tsx) 与 [局部样式](https://github.com/17hwliao/17hwliao-blog/blob/24813d93da2670ddd84b8f5533f2ef3f7f7fcc13/src/app/%28home%29/home.module.css)：主次跨度、内容分区、轻移箭头、按压反馈和短错峰入场。
- [内页主题语义层](https://github.com/17hwliao/17hwliao-blog/blob/24813d93da2670ddd84b8f5533f2ef3f7f7fcc13/src/features/appearance/ui-theme.css)：页面、控件与浮层共用外观角色，组件布局各自承担。
- [网格转场](https://github.com/17hwliao/17hwliao-blog/blob/24813d93da2670ddd84b8f5533f2ef3f7f7fcc13/src/components/reference-experience.tsx) 与 [散落相册](https://github.com/17hwliao/17hwliao-blog/blob/24813d93da2670ddd84b8f5533f2ef3f7f7fcc13/src/app/pictures/components/photo-scatter.tsx)：像素化切换、直接操作和空间连续性。

该次同时查看了本地已有构建（2026-11-26）的首页、文章目录、项目和相册页面。这里只提炼可复用的设计规律，工程约束由 `frontend-core` 维护；不表示博客所有实现都已满足这些约束，也不构成该源码提交的完整行为、性能或可访问性验证。当前多视图像素切屏、按钮和音效要求见 [Skill 入口](../SKILL.md)，与是否采用 Neon 分开处理。

未复制博客源码或素材；这里只提炼可复用的设计规律。

## 本地实现边界

- 视觉方向、tokens、组件和 starter 都由当前 Skill 维护，保持本地自足。
- 动效只描述可观察行为和生命周期，不绑定某个动画库。
- 音效使用本地 `blog-button-tick.wav` 或按参数等效合成，不引入外部播放模块。
- 真实应用的状态、异步、表单、权限、安全、性能和测试由 `frontend-core` 负责。

## 维护

只在后续实际使用暴露视觉问题或用户提出新偏好时调整。入口保持精简，新增细节按需放入 `references/` 或 `assets/`；不把单次例外改成全局禁令。
