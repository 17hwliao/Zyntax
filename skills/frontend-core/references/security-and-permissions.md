# 安全与权限

前端安全的目标不是“加几个校验”，而是让不可信输入、身份边界、会话、第三方代码和高权限操作都有明确防线。前端校验和隐藏按钮只改善体验，真正的授权、数据隔离和副作用保护必须在服务端生效。

## 先画信任边界

开始实现前，列出本次涉及的数据和边界：

| 边界 | 进入前端的不可信内容 | 必须确认 |
| --- | --- | --- |
| URL/路由 | 查询参数、路径、hash、返回地址 | 解析失败、开放重定向、注入 |
| 表单 | 文本、文件、富文本、隐藏字段 | 客户端校验不能替代服务端校验 |
| API 响应 | 字符串、HTML、URL、文件名、错误消息 | 按不可信内容处理，不直接插入 DOM |
| 浏览器存储 | localStorage、sessionStorage、IndexedDB、Cache | 是否含会话、PII、跨账号数据 |
| iframe/嵌入 | 第三方页面、宿主消息、postMessage | 来源、目标、schema、sandbox |
| 第三方脚本 | 分析、客服、地图、支付、A/B 测试 | 供应链、权限、隐私、CSP |
| 文件/下载 | MIME、扩展名、文件名、内容 | 服务端验证、对象 URL 清理、CSV 注入 |
| 日志/监控 | 错误、请求、用户输入、令牌 | 脱敏、采样、保留期限 |

敏感资产至少包括：会话凭证、刷新令牌、个人信息、租户数据、支付信息、管理操作、内部 ID、导出文件和错误堆栈。

## 安全不变量

- 授权在服务端执行。路由守卫、角色判断和隐藏按钮不是权限边界。
- 不可信内容默认按文本处理。需要 HTML 时使用可信的清洗库和明确 allowlist，不使用手写正则或“看起来安全”的字符串替换。
- 不使用 `eval`、`new Function`、字符串定时器和动态脚本执行不可信内容。
- 链接和重定向只允许明确协议；默认拒绝 `javascript:`、`data:`、`vbscript:` 和未知自定义协议。
- 会话令牌默认不写入 localStorage。优先使用服务端支持的 HttpOnly、Secure、SameSite Cookie；必须使用内存令牌时说明风险、生命周期和刷新策略。
- 不在 URL、日志、错误消息、埋点、source map 或客户端 bundle 中暴露密钥、令牌和个人敏感数据。
- Cookie 认证的状态变更请求需要 CSRF 防护；SameSite 是纵深防御，不自动等于完整 CSRF 方案。
- CSP 使用 HTTP 响应头作为主防线；`meta` 形式有指令限制，不能替代 `frame-ancestors`、`report-uri` 等头部能力。
- `postMessage` 必须校验来源、目标、消息类型和 schema；敏感消息使用明确 `targetOrigin`，不使用 `*`。
- iframe 使用最小 `sandbox` 和 `allow`；嵌入第三方页面时确认其来源、权限和隐私边界。
- 第三方脚本按最小必要引入，优先延迟加载、SRI（适用时）、CSP allowlist 和用户同意；不要默认加载未知脚本。
- 文件上传的 MIME、大小、扩展名和内容验证由服务端决定；前端预览不能证明文件安全。
- 下载文件名和内容按不可信处理；导出 CSV 时防止公式注入。
- 退出登录和账号/租户切换时清理查询缓存、草稿、在途请求、订阅和本地非必要数据。
- 错误提示给用户可行动的信息；诊断信息脱敏，不展示堆栈、令牌、SQL、内部路径或完整响应。
- 依赖使用锁文件；新增依赖前检查维护状态、安装脚本、权限和已知漏洞，不盲目执行来源不明的脚本。

## XSS 与内容渲染

| 内容 | 安全做法 | 禁止 |
| --- | --- | --- |
| 普通文本 | `textContent`、模板默认转义 | 拼 HTML 字符串 |
| 用户 Markdown | 解析后清洗，allowlist 标签/属性/协议 | 直接渲染原始 HTML |
| 富文本 | 可信清洗库 + 服务端二次校验 | 手写正则清洗 |
| URL | `new URL` 解析并校验协议/域名 | 直接放进 `href`/`src` |
| SVG | 可信来源、清洗或作为图片隔离 | 直接插入不可信 SVG |
| 错误消息 | 文本展示，脱敏 | 插入后端返回的 HTML |
| 样式值 | 受控 token/枚举 | 把用户输入拼进 `style` |

如果使用 `dangerouslySetInnerHTML`、`innerHTML`、`v-html` 或等价 API，必须在代码旁说明内容来源、清洗位置和允许的标签/属性。没有这些信息就不使用。

## CSRF、CORS 与请求

- Cookie 认证的写操作使用 CSRF token、双提交 Cookie 或服务端认可的等价方案；不要把 CSRF token 放在可被第三方读取的 URL。
- `SameSite=Lax/Strict` 按流程选择；跨站回调、嵌入和支付流程需要单独核对。
- CORS 不是授权机制；不要用宽松 CORS 解决前端报错。
- 预检、凭证模式、允许来源和自定义头按真实部署配置；本地开发和生产来源分开。
- 请求失败按状态和业务错误分类；认证失效走统一刷新/登录恢复，避免重定向循环。
- 重试只用于安全、幂等的读取；写操作依赖服务端幂等契约。

## 会话、登录与权限

- 登录后确认会话存储方式、过期、刷新、并发标签页和退出行为；并发 401 使用 single-flight/串行刷新，排队重放原请求，并协调跨标签页刷新，避免刷新令牌轮换造成登出循环。
- 路由守卫只负责导航体验；服务端每个受保护资源都要重新授权。
- 角色、租户、资源和字段级权限分别判断；不要只判断“是否管理员”。
- 账号/租户切换时取消在途请求、清空查询缓存、草稿和敏感页面状态。
- 退出时清理本地会话痕迹、缓存和跨标签页状态；服务端会话失效由服务端确认。
- 密码、OTP、恢复码不写入日志、分析事件或错误上报；不实现自制加密。
- 登录和敏感表单使用正确的 `autocomplete`，允许密码管理器；不阻止粘贴。
- 开放重定向只允许站内相对路径或明确 allowlist 域名。

## postMessage 与 iframe

安全接收示例：

```js
window.addEventListener("message", (event) => {
  if (event.origin !== "https://trusted.example") return;
  if (event.source !== iframeRef.current?.contentWindow) return;
  const data = parseAndValidateMessage(event.data);
  if (!data) return;
  handleTrustedMessage(data);
});
```

规则：

- 校验 `origin`，必要时校验 `source`。
- 对 `event.data` 做类型、字段、长度和枚举校验，不能直接当对象使用。
- 发送时使用明确 `targetOrigin`；敏感数据不广播。
- iframe 使用 `sandbox`、`allow`、`referrerpolicy` 和最小权限。
- 不把不可信 HTML 注入 iframe 的 `srcdoc`；必须使用时先清洗并配合 sandbox。

## CSP 与安全响应头

生产环境至少评估：

- `Content-Security-Policy`：`default-src 'self'`、明确的 `script-src`/`style-src`/`img-src`/`connect-src`/`frame-src`，禁止 `object-src`，限制 `base-uri` 和 `form-action`。
- `Strict-Transport-Security`（HTTPS 部署）。
- `X-Content-Type-Options: nosniff`。
- `Referrer-Policy`。
- `Permissions-Policy`。
- `frame-ancestors`/`X-Frame-Options` 防止非预期嵌入。
- 需要时使用 nonce/hash 替代 `unsafe-inline`；避免 `unsafe-eval`。

`meta` CSP 可用于静态演示，但不能覆盖所有头部指令。部署时以服务器/CDN 响应头为准，并在修改后检查控制台和实际资源加载。

一个需要按实际域名收紧的起点：

```http
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
```

不要为了消除控制台错误直接加入 `unsafe-inline`、`unsafe-eval` 或宽泛 `*`；先定位具体资源，再用 nonce/hash、明确域名或资源改造解决。

## 第三方脚本与供应链

- 只引入业务必需的第三方脚本；列出域名、用途、加载时机和数据访问范围。
- 分析、客服、地图和支付脚本按需加载；不要让它们阻塞首屏或获得不必要的 DOM/存储访问。
- 使用 SRI、版本锁定和 CSP allowlist（适用时）；定期检查依赖和脚本更新。
- 不执行来源不明的安装脚本、postinstall 脚本或远程代码。
- 外部链接使用 `rel="noopener noreferrer"`（`target="_blank"` 时），并校验 URL。
- 第三方 widget 失败不能带走主任务；提供降级和隐私说明。

## 文件、下载与导出

- 上传前端只做体验性预检；服务端验证类型、大小、内容、病毒和权限。
- 预览对象 URL 在替换或卸载时 `URL.revokeObjectURL`。
- 下载文件名不直接拼进响应头；由服务端安全生成。
- CSV/Excel 导出统一在导出层处理以 `=`, `+`, `-`, `@`、TAB、CR、LF 开头的单元格，以及前导空白后出现这些字符的值；采用符合下游产品的转义/前缀策略，并加入回归用例。
- 不把敏感文件内容写入日志、缓存或分析事件。

## 本地存储与缓存

- localStorage/sessionStorage 默认只放非敏感 UI 偏好；会话和 PII 需要明确理由与保护。
- IndexedDB/Cache Storage 中的数据按账号/租户隔离，退出或切换时清理。
- Service Worker 不缓存带认证的敏感响应，除非有明确的加密、过期和清理策略。
- 缓存键包含身份范围；避免跨账号读取旧缓存。

## 观测与错误

- 错误上报脱敏：移除令牌、Cookie、查询中的敏感参数、表单值和完整响应体。
- 关联 ID 可以上报，但不包含可猜测的敏感信息。
- 不把生产 source map 公开暴露；按需上传到受控错误平台。
- 日志级别和采样按风险设置；敏感操作保留审计线索但不记录秘密。

## 验收

- 所有不可信内容都有文本/清洗/URL 协议边界，代码中没有无说明的原始 HTML 注入。
- 授权由服务端验证；前端隐藏和守卫没有被当作安全证明。
- Cookie 认证的写操作有 CSRF 方案；CORS 没有被用来代替授权。
- 会话、令牌和 PII 没有进入 URL、日志、分析事件或不必要的持久化存储。
- `postMessage` 校验来源、来源窗口和 schema；iframe 有最小 sandbox。
- CSP/安全头在真实部署响应中存在；没有把 meta 当成全部防线。
- 第三方脚本有用途、来源、加载和失败降级；依赖锁定并经过检查。
- 账号/租户切换和退出会清理缓存、草稿、在途请求和敏感状态。
