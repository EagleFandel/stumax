# Stumax 网页学习工作台技术评估

- 调研日期：2026-07-29
- 场景：W3 技术评估
- 结论状态：用于网页设计规格与实施计划
- 约束：保留现有 Markdown、JSON 和 Python 契约；静态部署；本地优先；不引入账号、云数据库或 AI 裁定

## 1. 结论

采用以下组合：

```text
Astro 7 自定义静态站
  + Astro Content Layer glob loader
  + Pagefind 1.5 静态中文搜索
  + Dexie 4 本地 IndexedDB
  + Workbox Build 7 构建后离线缓存
  + 本地托管 Noto Sans/Serif SC variable fonts
```

不采用 Starlight 作为页面主题层。Starlight 本身成熟、可访问且支持组件覆盖，但本项目已经批准了自定义的桌面三栏、手机底部导航、永久信任条、证据页边栏和本地训练表单。为实现这些页面而覆盖 Starlight 的 PageFrame、Sidebar、Content、TOC、Header 和移动导航，会把升级风险转移到大量主题覆盖代码上。Astro 自定义布局更直接，同时仍使用 Astro 的内容加载、Markdown 渲染和静态生成能力。

## 2. 仓库约束

当前仓库有：

- 38 篇 `docs/handbook/2027/**/*.md`；
- 8 个模块；
- 59 条结构化规则；
- 34 个来源记录；
- 3 套项目训练量表；
- 现有 Python 内容校验、发布审计和指标汇总实现；
- 无前端工程、无 `package.json`、无锁文件、无 Git remote。

网页必须消费这些文件，不能复制成第二套 CMS 内容。浏览器指标必须与 Python 汇总在同一组 golden fixtures 上得到相同结果。

## 3. 已验证事实

### 3.1 Astro

2026-07-29 npm 元数据显示 `astro@7.1.5`，MIT 许可，要求 Node `>=22.12.0`，且不支持奇数 Node 主版本。官方安装文档同样要求 Node 22.12 或更高。

Astro 官方 Content Loader 文档说明：

- `glob()` loader 从 Astro 5 起提供；
- 可从文件系统任意目录加载 Markdown、MDX、Markdoc、JSON、YAML 和 TOML；
- `base` 可以是相对路径或 URL；
- `pattern` 相对 `base` 解析；
- 因此可以直接加载现有 `docs/handbook/2027` 与 `data/**/*.json`，无需搬运或复制内容。

### 3.2 Starlight

2026-07-29 npm 元数据显示 `@astrojs/starlight@0.41.5`，MIT 许可，peer dependency 为 Astro `^7.0.2`。官方文档允许用 CSS、自定义组件和全局组件覆盖改变默认 UI，并允许基于路由数据条件渲染。

判断：Starlight 适合常规文档站，但本项目的页面结构和训练交互已经超出“小量主题覆盖”。将其作为主题层会增加组件覆盖范围和后续升级耦合，因此不直接采用。它的可访问性和文档导航行为可作为实现参考。

### 3.3 Pagefind

2026-07-29 npm 元数据显示 `pagefind@1.5.2`，MIT 许可。官方文档说明：

- Pagefind 在静态站构建完成后建立索引；
- 浏览器端使用 WebAssembly 搜索，不需要服务器；
- 1.5 起推荐 Component UI，替代旧 Default UI；
- 中文 `zh` 有 UI 翻译和专门分词支持；
- `npx pagefind` 默认使用包含中日韩分词的 extended release；
- `data-pagefind-body` 可限定正文索引；`data-pagefind-ignore` 可排除证据侧栏、表单和其他不应搜索的内容。

因此 Pagefind 适合模块名、中文短语、规则 ID 和来源 ID 的本地搜索。仍需建立中文回归词组测试，不能只根据“支持中文”声明通过验收。

### 3.4 Dexie

2026-07-29 npm 元数据显示 `dexie@4.4.4`，Apache-2.0 许可。官方资料将其定义为 IndexedDB 的 TypeScript 友好封装，提供 Promise API、声明式 schema、事务、查询和版本升级。`db.version(N).stores()` 定义 schema；有数据变换时使用 `upgrade()`。

判断：直接手写 IndexedDB 会把事务、升级和浏览器差异处理散落到应用代码。Dexie 作为唯一浏览器数据访问层更稳妥。Dexie Cloud 不进入范围；所有数据保持本地。

### 3.5 PWA 与离线缓存

2026-07-29 npm 元数据显示：

- `@vite-pwa/astro@1.2.0` 的 peer dependency 仅声明 Astro 1 至 5；
- 当前 Astro 为 7.1.5；
- 因此不能把该集成作为批准架构；
- `workbox-build@7.4.1` 要求 Node `>=20`，MIT 许可。

Workbox 官方文档说明 `generateSW` 可在 Node 构建流程中生成包含预缓存和简单运行时缓存的 service worker；`injectManifest` 用于需要自定义逻辑的场景。本项目只需要静态正文、搜索索引、字体和应用壳离线读取，首版使用 `generateSW` 足够。

Service worker 只在生产构建注册；开发环境禁用，避免旧缓存掩盖代码和内容变化。每次发布必须显示内容版本并提供“有新版本，刷新更新”的非破坏提示。

### 3.6 字体

2026-07-29 npm 元数据显示：

- `@fontsource-variable/noto-serif-sc@5.3.0`，OFL-1.1，解包约 6.4 MB；
- `@fontsource-variable/noto-sans-sc@5.3.0`，OFL-1.1，解包约 4.9 MB。

采用本地托管而不是 Google Fonts，避免中国大陆网络可达性和隐私问题。只加载实际需要的字重，测量首屏字体请求与缓存后离线行为。规则 ID 使用系统等宽回退或本地轻量等宽字体；不为装饰加载额外中文字体。

## 4. 方案比较

| 方案 | 内容复用 | 自定义 UI | 本地训练 | 升级耦合 | 结论 |
|---|---|---|---|---|---|
| Astro 自定义布局 | 直接加载现有 Markdown/JSON | 完整控制 | 原生适配 | 低至中 | 采用 |
| Astro + Starlight | 文档能力强 | 需要覆盖多个核心组件 | 需另建应用页 | 中至高 | 参考，不采用主题层 |
| Vite SPA | 需自建 Markdown 路由和静态 SEO | 完整控制 | 适配 | 中 | 不采用 |
| 完整前后端应用 | 内容与数据库容易重复 | 完整控制 | 强 | 高 | 当前不采用 |

## 5. 复用策略

| 组件 | 策略 | 理由 |
|---|---|---|
| Astro Content Layer | 直接使用 | 可从现有目录加载 Markdown/JSON，避免内容复制 |
| Pagefind Component UI / API | 直接使用并主题化 | 静态、中文分词、无搜索服务 |
| Dexie | 直接使用 | 统一 IndexedDB schema、事务和迁移 |
| Workbox Build | 直接使用 | 当前 Astro PWA 集成 peer 范围不兼容 |
| Starlight | 借鉴实现 | 参考导航、可访问性和文档行为，不采用主题层 |
| 浏览器指标逻辑 | 自己写薄适配层 | 必须逐项匹配既有 Python 契约，不能引用第三方通用指标 |

## 6. ADR 草案

**Context**：内容已经稳定，但 Markdown 文件树、JSON 规则和 CSV/Python 工具对学生不够易读易用。网页必须提升阅读、速查、搜索、记录和复盘，同时不能弱化证据边界或产生第二套事实源。

**Decision**：使用 Astro 7 自定义静态布局；构建期直接加载原有内容；Pagefind 建中文索引；Dexie 保存个人数据；Workbox Build 在生产构建后生成离线缓存；不引入后端、账号、云同步或 AI 自动裁定。

**Consequences**：

- 静态托管和本地运行简单，内容仍由 Git 与现有 Python 校验控制；
- 自定义布局工作量高于普通文档主题，但不会被主题覆盖接口绑住；
- 浏览器数据默认只在单设备存在，必须提供 CSV 导入、导出、备份提醒和 schema migration；
- PWA 更新与内容版本必须显式处理；
- Node 版本、依赖和浏览器契约需要新增质量门。

## 7. 主要风险与缓解

1. **中文搜索只在简单词组上可用**：用模块名、规则 ID、来源 ID、长短中文词组和引号精确查询建立回归集。
2. **两套指标实现漂移**：JS 与 Python 共用 golden CSV，逐字段比较分母、未知答案、第三方练习、延迟未见和高信心错误结果。
3. **PWA 旧缓存**：开发环境禁用 service worker；生产显示版本更新；自动测试旧版本升级。
4. **浏览器数据丢失**：首次记录后提示备份能力；支持标准 CSV 往返；清空前要求导出或明确确认。
5. **字体拖慢首屏**：只打包必要 variable fonts 和字重；正文在字体未加载时保持稳定尺寸；设字体与首屏预算。
6. **静态 UI 包装出虚假权威**：所有状态从 JSON 生成；页面级、数字级和规则级契约测试阻止错误标签。

## 参考来源

- Astro Content Loader Reference: https://docs.astro.build/en/reference/content-loader-reference/
- Astro Install and Setup: https://docs.astro.build/en/install-and-setup/
- Starlight Component Overrides: https://starlight.astro.build/guides/overriding-components/
- Pagefind Overview: https://pagefind.app/llms.txt
- Pagefind Multilingual Search: https://pagefind.app/docs/multilingual/index.md
- Pagefind Indexing: https://pagefind.app/docs/indexing/index.md
- Dexie Documentation Guide: https://dexie.org/llms.txt
- Dexie Version Upgrade: https://dexie.org/docs/Version/Version.upgrade()
- Workbox Build: https://developer.chrome.com/docs/workbox/modules/workbox-build
- Astro GitHub: https://github.com/withastro/astro
- Starlight GitHub: https://github.com/withastro/starlight
- Pagefind GitHub: https://github.com/Pagefind/pagefind
- Dexie GitHub: https://github.com/dexie/Dexie.js

版本、peer dependencies、许可和解包大小来自 2026-07-29 的 npm registry 与 GitHub metadata 查询；实施时由 lockfile 固定，不能假定未来版本仍保持相同契约。
