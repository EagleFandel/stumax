# Stumax 网页学习工作台完整设计规格

- 版本：Web Design v1.0
- 日期：2026-07-29
- 状态：用户已批准；独立规格复审完成，实施契约已补强
- 内容发布基线：`2027.1.0-PROVISIONAL`
- 目标考试：2027 上海秋季高考英语
- 制度基线：2026 官方资料
- 视觉规范：仓库根目录 `DESIGN.md`
- 技术调研：`docs/research/2026-07-29-web-stack-evaluation.md`

## 1. 产品定义

本项目把现有《上海高考英语解题操作系统》变成响应式静态网页学习工作台。它不是把 Markdown 换一种字体，也不是建立新的题库或 AI 判分平台。

网页同时承担六个任务：

1. 让 38 篇手册正文适合长期、连续阅读；
2. 让学生能从考试地图、首次诊断和单一主模块开始，不在文件树中迷路；
3. 让 SOP、速查卡、停止条件和回退动作在做题时快速可达；
4. 让 59 条规则和 34 个来源的证据边界可以从正文直接核查；
5. 让训练记录、CSV 往返和每周复盘不再依赖手工编辑文件；
6. 在所有页面维持 `PROVISIONAL`、年份、答案身份、训练量表和版权边界。

一句话产品记忆点：**像一本有页边批注的专业训练手册，安静、可信，而且总能告诉学生下一步做什么。**

## 2. 目标与非目标

### 2.1 目标

- Markdown、JSON 和现有 Python 工具保持权威内容层；网页只生成视图和个人本地数据。
- 首页是可直接使用的学习工作台，不是营销落地页。
- 桌面、平板和手机都支持连续阅读、全文搜索、速查、记录和复盘。
- 没有 JavaScript 时，全部公共手册、规则和来源仍可阅读。
- 用户数据默认只留在当前设备，并能导入导出既有 CSV 格式。
- 搜索、网页指标和离线缓存都有自动化契约测试。
- 任何 UI 不得把可用、已验证、官方、研究支持和个人有效混成一个状态。

### 2.2 非目标

- 不引入账号、云同步、教师角色、多人协作或后端数据库。
- 不抓取、OCR、缓存或分发 `link_only` 与许可未知的完整试卷、音频和商业解析。
- 不生成高考预测分、提分预测、能力等级、排行榜或打卡奖励。
- 不让 AI 自动更改正确答案、正式评分、人工裁决或公共规则状态。
- 不把 2026 数字展示成 2027 已确认制度。
- 不把训练量表换算为上海高考正式分数。
- 不在网页维护第二份手册正文、规则动作或来源元数据。

## 3. 已批准的视觉方向

用户在浏览器视觉对照中依次批准：

- `A`：编辑式手册；
- `A2`：按内容职责分配字体；
- `L1`：桌面书架导航、正文书页、页边批注；
- `M1`：手机顶部上下文、单栏正文、底部主导航；
- `C1`：青墨纸白配色；
- 最终组合验收稿。

精确字体、字号、行距、颜色、间距、布局、组件和动效见 `DESIGN.md`。实施不得使用框架默认主题替代这些决定。

## 4. 产品形态选择

### 方案 A：纯文档站

优点是构建简单、阅读和搜索成熟。缺点是训练仍依赖 CSV 与命令行，无法完成现有系统最重要的反馈闭环。

### 方案 B：静态内容站 + 本地交互，采用

构建时从 Markdown/JSON 生成所有页面和搜索索引；浏览器用 IndexedDB 保存个人记录；CSV 导入导出与 Python 契约互通。部署仍是静态文件。

### 方案 C：完整前后端学习平台

可以支持账号和多端同步，但会引入身份、隐私、迁移、备份、服务运维和内容副本。当前证据条件和用户范围不支持这一复杂度。

## 5. 核心用户旅程

### 5.1 首次进入

1. 首页显示当前发布、目标年份、制度基线和“训练系统，不是官方教材”。
2. 用户选择“从零开始诊断”。
3. 零数据用户只确认主模块、材料来源/年份和答案身份，然后进入一份此前未见的完整任务；不允许凭自我印象选择最早错误阶段。
4. 保存合格首次记录后，用户才按该记录选择最早错误阶段，并从对应规则动作中确认本周唯一动作和撤回条件。
5. 若尚无合格记录，只输出“先收集一份合格首次记录”；`errorStageId` 与 `sourceAttemptId` 均为 `null`，不生成个人能力结论。
6. 有记录时输出四行：主模块、主要错误阶段、本周唯一动作、撤回条件。
7. 不输出预测分或能力等级。

### 5.2 学习一个模块

1. 从模块总览进入一个模块。
2. 固定四视图：地图、完整 SOP、速查、训练闭环。
3. 正文中点击规则 ID 查看证据摘要；规则也有独立静态页面。
4. 阅读位置可以本地保存，但只能叫“阅读位置”，不能叫“掌握度”。
5. 下一步动作始终回到本模块，不同时激活八个模块。

### 5.3 做题时速查

1. 进入模块速查视图。
2. 只显示触发、当前动作、停止条件和回退链。
3. `PROVISIONAL`、年份、规则 ID 和异常回退仍可见。
4. 卡住时一键跳到最早失败阶段，不从头无目标重读。

### 5.4 记录首次作答

1. 先记录材料、年份和答案身份。
2. 再记录首次答案、信心、用时、证据、规则和错误阶段。
3. `unknown` 时禁用对错和得分；`third_party` 只进入练习指标。
4. 首次答案不可被订正静默覆盖；订正另存为 revision。
5. 用户可立即导出标准 CSV。

### 5.5 每周复盘

1. 分开展示正式/人工裁定、第三方练习和未知答案记录。
2. 查看高信心错误、最早错误阶段、延迟未见迁移、用时和数据质量。
3. 每周只推荐一个个人下一动作和撤回条件。
4. 不把百分比转换成高考预测或人格判断。

### 5.6 证据核查

1. 从正文、搜索结果或证据索引进入规则。
2. 查看状态、版本、适用、不适用、回退、失败模式、来源、反例搜索和验证 ID。
3. 来源页只展示元数据、必要短引和外链。
4. 官方背景来源不能自动把完整操作规则升级为上海已验证。

## 6. 信息架构与路由

根路径 `/` 展示当前发布的学习工作台，同时提供明确年份入口。内容路由以考试年份为一级边界。

| Route | Purpose |
|---|---|
| `/` | 当前发布工作台与年份入口 |
| `/2027/` | 2027 学习工作台 |
| `/2027/start/` | 首次诊断 |
| `/2027/modules/` | 八模块总览 |
| `/2027/modules/:module/` | 模块入口与四视图导航 |
| `/2027/modules/:module/map/` | 能力/错误地图 |
| `/2027/modules/:module/sop/` | 完整 SOP |
| `/2027/modules/:module/quick/` | 速查模式 |
| `/2027/modules/:module/training/` | 训练闭环 |
| `/2027/rules/:ruleId/` | 完整规则合同 |
| `/2027/practice/` | 训练记录与导入导出 |
| `/2027/review/` | 每周复盘 |
| `/2027/plan/` | 日周循环与十二周可调整路径 |
| `/2027/exam/` | 考试地图与考试日回退 |
| `/2027/evidence/` | 证据状态、规则目录、阻断条件 |
| `/sources/:sourceId/` | 来源元数据与外链 |
| `/research/` | 公开研究附录索引 |
| `/research/:slug/` | 公开研究附录；不复制外部受限正文 |
| `/downloads/templates/:filename` | 版本化 CSV 模板下载 |
| `/about/version/` | 当前版本、限制、变更与更新条件 |

规则抽屉只是同一规则页的增强入口。所有抽屉内容必须存在可复制、可打开、无 JavaScript 可访问的永久 URL。

### 6.1 源文件到公开路由的唯一映射

构建层维护一份可测试的 route manifest；Markdown 渲染、导航、搜索、静态路径和链接审计全部读取它，不各自猜路由。

| Source | Public route |
|---|---|
| `00-exam-map.md` | `/2027/exam/#exam-map` |
| `01-system-map.md` | `/2027/modules/#system-map` |
| `02-diagnostic-start.md` | `/2027/start/#diagnostic-guide` |
| `03-daily-weekly-cycle.md` | `/2027/plan/#daily-weekly-cycle` |
| `04-twelve-week-path.md` | `/2027/plan/#twelve-week-path` |
| `05-exam-day.md` | `/2027/exam/#exam-day` |
| `:module/01-*.md` | `/2027/modules/:module/map/` |
| `:module/02-sop-beginner.md` | `/2027/modules/:module/sop/` |
| `:module/03-quick-card.md` | `/2027/modules/:module/quick/` |
| `:module/04-training-loop.md` | `/2027/modules/:module/training/` |
| `docs/research/:file.md` | `/research/:file-slug/` |
| `templates/:file.csv` | `/downloads/templates/:file.csv` |

模块源文件以 `data/modules/modules.json` 的 `handbook_files` 为准，不能假设地图文件都叫 `01-map.md`。合并页给每篇源文档一个固定顶层锚点；源文档内部标题使用 `document-prefix--github-slug`，重复标题按出现顺序追加 `-2`、`-3`。构建期 Markdown 插件把相对 `.md`、`.csv` 和 `#anchor` 链接改写到 manifest；未知目标、未知锚点、重复公开路由或输出后失效链接均使构建失败。

所有 URL 通过 base-aware helper 生成。默认 `SITE_BASE_PATH=/`，同时在非根子路径构建中验证 Astro assets、Pagefind 和 service worker scope；不依赖 SPA fallback，输出保持 `trailingSlash: always` 的目录式 HTML。

## 7. 页面规格

### 7.1 工作台首页

- 永久信任条；
- “继续当前主模块”或“从零开始诊断”；
- 当前唯一动作和撤回条件；
- 本地数据状态与最近备份提示；
- 当前版本边界；
- 不展示八个模块的统一完成率、虚构进度或营销 Hero。

空状态时：首页只要求完成一次诊断，不生成假数据或默认能力结论。

### 7.2 首次诊断

诊断是 attempt-led 两阶段流程：

1. **零数据阶段**：主模块、材料身份、答案身份、未见任务和首次作答记录。若没有合格记录，只能保存“收集一份合格首次记录”的动作。
2. **有记录阶段**：从一条不可变首次记录出发，选择最早错误阶段，再由该阶段关联规则中确认一个可编辑的个人动作和撤回条件。

每一步可以返回修改，但一旦首次记录落库，只能新增 revision，不能改写首次答案。没有来源和答案身份时不得评分；没有 `sourceAttemptId` 时不得选择错误阶段。

输出保存为本地 `personalAction`，包括：

- moduleId；
- errorStageId、自然语言待归类项或 `null`；
- action；
- withdrawalConditions；
- createdAt；
- sourceAttemptId 或 `null`；
- contentVersion。

动作不由 AI 或隐藏公式裁决。系统可列出该错误阶段关联规则的 `student_action` 作为候选，最终值由用户确认并固定标为 `PERSONALIZED`。

### 7.3 模块总览

八个模块全部可浏览，但 UI 只突出当前主模块。每个模块显示：

- 中文标题；
- `内容可用`；
- 规则成熟度；
- 解决的任务；
- 主要限制；
- 四视图入口。

不得使用绿色勾表示模块已通过上海验证。

### 7.4 模块正文

- 桌面 L1 三栏；
- 中央正文最大 `42rem`；
- 右栏显示本页目录和证据摘要；
- SOP 阶段保留规则 ID、停止条件、回退、安全例和误用例；
- 深链接锚点稳定；
- 阅读位置按 route + heading ID 保存；
- 打印保留版本、状态、规则 ID 和回退。

### 7.5 速查模式

- 不新写速查内容，读取现有 quick-card Markdown；
- 固定展示触发、动作、停止、回退；
- 提供返回完整解释和打开规则证据的入口；
- 手机端可从顶部或底部快速切换；
- 不能永久隐藏信任条。

### 7.6 规则页与证据抽屉

显示四个独立维度：

1. 内容完整度；
2. 规则成熟度；
3. 证据类型；
4. 答案权威性仅在相关训练上下文显示。

规则页字段全部来自 `data/rules/*.json`。缺字段时构建失败，不在 UI 中补猜。

### 7.7 训练记录

按字段组组织表单，不照 CSV 顺序堆一列：

1. 材料与来源；
2. 首次作答；
3. 答案/评分身份；
4. 信心与用时；
5. 证据和错误阶段；
6. 下一动作。

行为约束：

- `key_status=unknown` 时 `is_correct/score/max_score` 保持空值；
- `third_party` 显示“练习反馈，不能验证规则”；
- 主观题要求 rubric ID/version/scoring basis/rater/adjudication status；
- AI 反馈固定标为“第二意见”；
- 删除记录是可恢复或需明确确认的操作；
- 清空数据库前提示导出完整备份。

### 7.8 每周复盘

默认按模块和时间窗口过滤。显示：

- 记录数与数据质量；
- validation-eligible 与 third-party 分开结果；
- unknown 数量；
- delayed unseen；
- high-confidence errors；
- median seconds；
- error-stage distribution；
- 一个下一动作候选和撤回条件。

图表必须有等价文本或表格。样本少时显示原始记录，不用百分比制造稳定结论。

### 7.9 考试与证据页

- 2026 已确认基线与 2027 待确认并排展示；
- 任何数字就地显示年份和状态；
- 外部阻断条件来自 `data/release.json`；
- 来源链接不做代理缓存；
- 考试日页优先显示题面/监考指令和异常回退。

## 8. 导航与响应式行为

### 8.1 Desktop

- 左栏约 14rem；
- 正文最大 42rem；
- 右栏约 15rem；
- 信任条跨全宽；
- 页面内容不放入装饰卡片；
- 左栏负责全局，右栏只负责当前页和证据。

### 8.2 Tablet

1. 先把右栏变成证据/目录抽屉；
2. 再把左栏变成书架抽屉；
3. 正文仍保持舒适版心；
4. 抽屉关闭后焦点返回触发按钮。

### 8.3 Mobile

- 顶部：目录、当前章节、证据；
- 底部：开始、模块、训练、复盘；
- 正文 17px / 1.82，左右 16px；
- 固定控件预留安全区；
- 触控目标至少 44px；
- 表格转换为定义列表或分组行；
- 任何 sticky 元素不得遮挡标题、输入焦点或最后一行内容。

## 9. 搜索

使用构建后 Pagefind 1.5 Component UI 或底层 API。搜索索引包括：

- 手册标题和正文；
- 模块名；
- 规则 ID、标题和 student action；
- 来源 ID、标题和发布机构；
- 文档类型、年份和状态 metadata。

排除：

- `private/**`；
- 浏览器用户记录；
- 表单值；
- 重复的导航和页边说明；
- 未授权外部正文。

搜索结果显示标题、模块/类型、状态、短摘要和永久链接。中文回归至少包含：模块名、`最小充分证据`、`停损`、`非官方评分`、规则 ID、来源 ID、连续无空格中文和带引号精确查询。

## 10. 本地数据设计

使用 Dexie 4 管理 IndexedDB。数据库名固定为 `stumax-learning-workspace`，schema 只通过 `db.version(N)` 递增；不得把 schema 版本写进数据库名后绕过迁移链。每条业务记录保存 `contentVersion`，所有时间使用 ISO 8601 UTC 字符串。

v1 表与主键/索引：

| Table | Primary key / indexes | Required ownership rule |
|---|---|---|
| `attempts` | `attemptId`; `attemptedAt,module,materialId,keyStatus,importBatchId` | canonical attempt v2；首次答案和首次元数据不可原地修改，只可软删除 |
| `attemptRevisions` | `revisionId`; `attemptId,revisedAt,importBatchId` | 订正、反馈和后续变化；父 attempt 不存在时拒绝写入 |
| `subjectiveReviews` | `reviewId`; `attemptId,module,adjudicationStatus,importBatchId` | 对应主观双评；父 attempt 与模块必须一致 |
| `fullPaperBudgets` | `profileId`; `examYear,module,importBatchId` | schema-preserving 本地记录；Python validator 完成前不生成派生指标 |
| `personalActions` | `actionId`; `moduleId,createdAt,sourceAttemptId` | 只保存 `PERSONALIZED` 动作，不覆盖公共规则 |
| `readingPositions` | `[route+headingId]`; `updatedAt` | 只表示阅读位置，不表示掌握度 |
| `settings` | `key` | 仅 UI 偏好、备份提示和脏表单状态 |
| `imports` | `importBatchId`; `createdAt,fileHash,status` | 保存 preview/committed/rolled_back、逐行错误与导入 schema |

`attempts` 额外保存 `deletedAt: string | null`；删除只设置 tombstone，恢复只清除 tombstone。revision 和 review 不级联硬删。个人动作的 `sourceAttemptId` 可空，但非空时必须引用存在且未硬删除的 attempt。

迁移规则：

- 每个 schema 变化显式增加版本；
- 数据变换使用 Dexie `upgrade()`；
- 迁移前后运行 fixture；
- 失败时 transaction 回滚，不清空旧库，仍用 recovery connection 提供只读 JSON 导出与重试；
- `blocked` / `versionchange` 时通知其他标签页关闭旧连接；拒绝时保持旧页只读，不强制清库；
- canonical 公共规则状态永不写入或被个人表覆盖。

完整 JSON 备份顶层固定包含 `format: "stumax-local-backup"`、`schemaVersion`、`contentVersion`、`exportedAt`、每张表的数组和 SHA-256 内容校验。恢复先完整 Zod 校验并在单一事务中执行；默认 `merge`，主键冲突整批中止，另提供明确确认后的 `replace-local-database`。替换只影响本地个人库，不影响公共内容。

## 11. CSV 与指标契约

### 11.0 Canonical attempt v2

`templates/attempts.csv` 升级为 schema v2，并由 Python 与 TypeScript 共用以下新增字段：

- `schema_version`：固定 `2`；旧模板缺失时按 v1 导入；
- `response_status`：`recorded / blank / not_captured`；
- `response_kind`：`choice / short_text / long_text / transcript / none`；
- `first_response`：原始首次答案或文本；`recorded` 时非空，`blank` 与 `not_captured` 时为空。

主观题首次稿也保存在 attempt v2 的 `first_response`；`subjectiveReviews` 只保存评分与裁决，不代替原稿。新增 `templates/attempt-revisions.csv` 保存 `revision_id,attempt_id,revised_at,revision_type,revised_response,feedback_authority,note`。旧 `reading-attempts.csv` 的 `answer` 转为 `first_response` + `recorded`；旧通用 v1 因没有答案字段，转为 `not_captured`，UI 必须显示“旧记录未保存首次答案”，不能猜测或补空白答案。Python parser、CLI、网页导入导出和 golden fixtures 必须同时支持 v1 -> v2 单向迁移。

### 11.1 导入

- 使用结构化 CSV parser，不手写逗号拆分；
- 校验必需表头、布尔值、数字范围、枚举和跨字段约束；
- 先预览有效行、警告和拒绝行，再确认写入；
- 整批导入使用事务；失败可回滚；
- attempt 重复 ID 不允许替换原记录，只能整批中止、跳过，或生成新 ID 后作为新 attempt 导入；任何选择都必须在 preview 中逐行显示。
- CSV fixture 覆盖 UTF-8 BOM、引号、逗号、CRLF、字段内换行、空字段、公式注入前缀和 legacy migration。

### 11.2 导出

- 字段顺序与现有模板一致；
- 空值保持空，不用 `0`、`false` 或猜测值填充；
- UTF-8，兼顾常见表格软件读取；
- 文件名包含数据类型、日期和 schema 版本；
- 支持完整 JSON 备份作为数据库恢复格式，但 CSV 始终是训练数据互操作格式。

### 11.3 指标

网页指标必须逐项复现现有 Python 语义。使用同一组 golden CSV 对比：

- unknown 不进入任何得分分母；
- official/human_adjudicated 与 third_party 分开；
- delayed unseen 定义一致；
- high-confidence threshold 一致；
- median 与空数据行为一致；
- 主观量表继续输出 `training_only`，不换算官方分。

若 JS 与 Python 不一致，网页不显示冲突指标并提示导出后使用 Python 汇总；不得静默选一个结果。

网页指标使用 `{value, numerator, denominator}` 显示模型。Python 保留现有数值语义并补充分母计数；`denominator=0` 时 UI 显示“暂无可计算记录”，绝不显示 `0%`。当前筛选范围内可评分样本 `n < 5` 时，比例只显示为原始 `x / n` 和记录列表，不渲染百分比；这是防止小样本误导的 UI 保护阈值，不是统计显著性结论。

“数据质量”不是一个综合分，只列出以下计数：材料身份缺失、`unknown` 答案、v1 `not_captured` 首次答案、未归类错误阶段、未裁决主观分歧和 validation-eligible 记录数。下一动作不自动从百分比生成：用户从高信心错误、任务漏项、最早错误阶段和未见迁移记录中选择一个阶段，再确认关联规则动作与撤回条件；没有确认就保持“待选择”，不制造推荐。

## 12. Offline 与版本更新

- Astro 生成静态 HTML；
- Workbox Build 在 Astro、Pagefind 和输出审计之后运行 `generateSW`；`globDirectory=dist`，precache 明确覆盖目录式 HTML、静态 JS/CSS、Pagefind JS/WASM/索引分片、同源字体和模板下载；单资源上限固定 8 MiB；
- 首次完整访问后缓存应用壳、手册、规则、来源、搜索索引和字体；
- service worker 开发环境禁用；
- 用户数据本来就在 IndexedDB，不依赖网络；
- `skipWaiting=false`、`clientsClaim=false`、`cleanupOutdatedCaches=true`；发现 waiting worker 时显示非破坏更新提示；
- 用户正在填写表单时不强制刷新；
- 只有所有标签页均无脏表单且用户确认更新后，才发送 `SKIP_WAITING`；`controllerchange` 发生后再安全刷新；标签页用 `BroadcastChannel` 协调，缺失时退回 `storage` event；
- 更新前确认本地数据 schema 可迁移；
- 离线时外部来源链接明确显示“需要联网”，不缓存受限正文。

构建审计解析 precache manifest，缺少任一公共 HTML、Pagefind 运行资产或字体即失败。E2E 同时覆盖首次安装、离线重启、旧 worker waiting、新旧资源不混用、脏表单延迟激活和多标签页 `versionchange`。

## 13. 渐进增强

无 JavaScript 时必须可用：

- 38 篇手册；
- 模块、规则、来源与考试地图；
- 基本导航和锚点；
- 打印；
- CSV 模板下载。

需要 JavaScript 的增强：

- 搜索模态框；
- 抽屉；
- 阅读位置；
- 诊断向导；
- 本地训练记录；
- 指标与导入导出；
- PWA 更新提示。

JS 加载失败时不显示空白骨架或无限 loading；保留静态正文和明确的模板/CLI 回退。

## 14. 技术架构

### 14.1 Stack

- Node 24，`package.json` engines 固定受测范围并提交 lockfile；
- npm，避免额外包管理器前置要求；
- Astro 7，自定义 layouts/components；
- Astro Content Layer `glob()` 直接读取现有 Markdown/JSON；
- strict TypeScript；
- Pagefind 1.5；
- Dexie 4；
- Workbox Build 7；
- Fontsource variable Noto Sans/Serif SC；
- Lucide Astro 用于图标按钮；
- Playwright + axe-core 做浏览器验收。

实施时锁定准确版本。不得直接使用当前 peer dependency 未覆盖 Astro 7 的 `@vite-pwa/astro@1.2.0`。

JSON 内容不是“一文件一页面”直接使用。构建适配层把 `modules.json`、每个 `rules/*.json`、`sources.json` 和 `rubrics.json` 的顶层数组展开为按稳定 ID 索引的只读记录，并用 Zod 校验重复 ID、模块/规则/来源外键、枚举和必填字段。`getStaticPaths()` 只消费该 typed catalog；组件不得自行读取原始 JSON。

### 14.2 Build Pipeline

```text
Python content validation + release audit
        ↓
Astro content sync and static build
        ↓
Route and rendered-link audit
        ↓
Pagefind index build
        ↓
Workbox service worker generation
        ↓
Static artifact contract tests
```

生产构建在 Python 内容校验或发布审计失败时立即停止。CI 再运行全套 Python 单测、TypeScript、Astro、Pagefind、PWA 和 Playwright 验收。

### 14.3 Source Boundaries

- `docs/handbook/2027`：教学叙述；
- `data/modules`：导航和模块状态；
- `data/rules`：规则详情；
- `data/sources`：来源元数据；
- `data/release.json`：全局状态和外部阻断；
- `data/exams/2027.json`：年份基线与未知项；
- `data/rubrics`：训练量表；
- `templates`：CSV 契约；
- IndexedDB：仅个人数据和 UI 偏好。

## 15. 错误、空状态与恢复

| Situation | Required behavior |
|---|---|
| 无个人数据 | 显示首次诊断，不生成假指标 |
| unknown answer | 禁用对错/得分，保留过程记录 |
| CSV 表头错误 | 列出缺失/多余字段，不导入 |
| 部分行无效 | 预览每行错误，默认不做部分静默导入 |
| IndexedDB 不可用 | 进入只读模式，提供 CSV 模板与 CLI 回退 |
| Storage quota | 停止写入，保留表单内容，提示导出/释放空间 |
| Migration failure | 保留旧库，提供导出和重试，不自动清空 |
| Search unavailable | 保留目录和规则索引，不阻断阅读 |
| Offline external link | 告知需要联网，不伪造缓存内容 |
| New app version | 延迟到安全时机刷新，先保护未提交表单 |
| 2027 official conflict | 相关事实/规则进入冲突状态并指向更新说明 |

## 16. 隐私、版权与安全

- 默认无遥测；
- 不把个人记录发送到服务器；
- 不在 URL、搜索索引、日志或静态 HTML 中包含个人答案；
- 导入文件只在浏览器处理；
- `private/**` 永远不进入构建上下文或搜索；
- 外链使用安全属性并明确离站；
- service worker 不缓存未知第三方源；
- 对 CSV 公式注入风险进行导出转义；
- Markdown 渲染禁止不可信脚本和任意 HTML 注入；
- CSP、依赖审计和静态部署安全头进入发布清单；
- 删除、清空和覆盖属于需要明确确认的操作。

## 17. 可访问性与可读性验收

- WCAG 2.2 AA；
- `lang=zh-CN`；
- 跳过导航链接、语义 landmarks 和正确标题层级；
- 全键盘导航、可见焦点、抽屉焦点管理；
- 状态不只靠颜色；
- 200% zoom 无重叠和截断；
- 360px 宽无水平页面滚动；
- 正文 17px / 1.82，最大 42rem；
- 控件 44px 以上；
- 支持 reduced motion；
- 屏幕阅读器能读出表单错误、导入结果和更新提示；
- 打印版保留来源、状态和回退。

## 18. 性能与可维护性

- 内容页优先静态 HTML，不对整站 hydration；
- 只给搜索、抽屉、表单、复盘和更新提示加载 islands；
- 非搜索首屏关键 JS 初始目标不超过 100 KB gzip，超出必须记录原因；
- 字体只加载两族必要 variable files 和实际字重；
- 预留字体尺寸，避免布局跳动；
- 以参考移动设备检查 LCP、CLS 和交互延迟；
- Pagefind、字体和 PWA 作为独立体积项报告；
- 每个发布保存构建体积基线，超过 10% 需要解释；
- 不因追求单一 Lighthouse 分数删除证据边界或可访问性文本。

## 19. 测试与质量门

### 19.1 现有门禁

- Python compile；
- `validate_content.py`；
- `audit_release.py`；
- 103 项现有单测；
- 现有 Markdown 内部链接。

### 19.2 新增门禁

1. **Coverage contract**：38 篇手册、8 模块、59 规则、34 来源全部有预期页面或入口。
2. **Route contract**：路由、文件链接、标题锚点无遗漏和重复。
3. **Evidence UI contract**：状态、年份、未知字段和训练量表从 JSON 生成且不失真。
4. **Search contract**：中文、规则 ID、来源 ID 可命中；private 和用户数据不进入索引。
5. **CSV parity**：浏览器 CSV 被 Python parser 接受；v1/v2、BOM、引号、字段内换行、公式注入和 JS/Python golden metrics 一致。
6. **IndexedDB**：事务、不可变首次答案、重复 ID、升级、失败恢复、多标签页 `blocked/versionchange`、导入回滚和原子备份恢复。
7. **PWA**：生产注册、开发禁用、precache manifest 完整性、首次安装、离线阅读/搜索、waiting update、脏表单保护和旧版本升级。
8. **Accessibility**：axe、键盘、焦点、live region、200% zoom、reduced motion。
9. **Responsive visual**：1440x900、1024x768、390x844、360x800 截图对比。
10. **Print**：速查卡、完整 SOP 和考试日页打印不丢状态或回退。
11. **No-JS**：全部公共正文可读，关键路由可达。
12. **Privacy**：构建产物和搜索索引不含 `private` 路径、个人数据或受限全文。
13. **Deployment**：根路径和非根 `SITE_BASE_PATH` 均通过路由、资源、Pagefind、service worker scope 与深链接测试；通用静态产物不宣称自动提供主机安全头，部署清单必须验证目标主机的 CSP、HSTS、MIME 和缓存头。

Playwright 浏览器矩阵至少覆盖 Chromium、Firefox 和 WebKit 的核心读取/表单/IndexedDB 流程；service worker 专项在支持且行为稳定的项目中运行，并保留跨浏览器 IndexedDB 升级与导入回滚测试。渲染链接审计逐一验证 route manifest 中的源链接、改写后锚点和模板下载，不以“路由类别存在”代替实际目标验证。

### 19.3 E2E Journeys

- 首页 -> 首次诊断 -> 选择模块 -> 生成一个动作；
- 模块 -> SOP -> 规则证据 -> 来源外链；
- 模块 -> 速查 -> 回退链 -> 完整解释；
- 记录 unknown 答案 -> 复盘中不出现正确率；
- 导入 third_party -> 只进入练习指标；
- 主观双评 -> 未裁决分歧保持可见；
- CSV 导出 -> Python 汇总通过；
- 离线重启 -> 正文、搜索和本地记录可用；
- 内容版本更新 -> 未提交表单不丢失。

## 20. 完成标准

网页系统完成必须同时满足：

1. 所有公共内容、规则、来源和边界可从 UI 到达；
2. 首页、诊断、八模块、搜索、速查、训练、复盘、考试和证据流程可用；
3. 桌面 L1 和手机 M1 符合 `DESIGN.md`；
4. CSV 往返与 Python 指标契约一致；
5. 用户数据本地可备份、迁移和恢复；
6. 无 JavaScript 时公共内容可读；
7. 离线和版本更新通过测试；
8. 可访问性、响应式、打印和视觉回归通过；
9. 不引入新的证据、评分、版权或 2027 制度越界；
10. 所有测试和审计通过，且工作树只包含预期变更。

## 21. 外部限制

网页化不能解除以下阻断：

- 2027 官方制度、任务与评分仍未完全确认；
- 尚无合法、冻结、带权威答案的上海正式验证语料；
- 官方主观题量表不可用；
- 部分听说材料和商业资料受访问或许可限制；
- 多设备同步、教师裁定和人工双评需要未来单独授权与架构。

这些限制不阻止静态网页和本地训练工具交付，但继续阻止公共规则升级为 `VALIDATED-SH`。
