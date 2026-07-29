# Changelog

## 2027.1.0-PROVISIONAL - 2026-07-29

### Available now

- 八个 `AVAILABLE` 模块：语法词汇语篇、完形、阅读理解、概要写作、中译英、情境写作、听说稳定能力层、整卷计时与两次机会。
- 每个模块均有能力/任务地图、SOP、速查卡、训练闭环、规则文件和系统导航入口；所有公开规则目前均为 `PROVISIONAL`。
- 统一作答日志、主观题训练量表与个人整卷预算可记录训练数据；项目量表始终是训练用途，不能换算 2027 官方分数。

### Evidence contracts

- 每条公开规则均声明规则 ID、状态、来源、适用/不适用边界、回退、失败模式、证据基础、反例搜索和验证 ID；无冻结验证 ID 的规则不得标为 `VALIDATED-SH`。
- 研究文献统一使用 D 层并拆分 canonical publisher/venue；官方背景来源不再给整条操作步骤附加 `OFFICIAL-*` 标签，学生动作保持 `HYPOTHESIS` 或有条件的 `RESEARCH-SUPPORTED`。
- 公开仓库只保存链接、元数据、必要短引和原创分析；许可未知材料和受限听说模拟均为 `link_only`，合法私有材料保持 Git 忽略。
- 听说只发布稳定能力层：2025+ 与历史结构隔离，2027 任务字段保持 `UNKNOWN`，模拟等第不解释为正式分数。
- 作答汇总把正式答案/人工作答裁定、第三方练习和未知答案分开统计；未知答案可保留过程记录，但不能声明对错或进入得分分母。

### Known external blockers

- 2027 官方考试组织、时长、机会、题型结构与评分细节尚未确认。
- 尚未登记同时具备合法使用资格、权威答案的上海正式考试冻结验证语料。
- 2027 主观题官方评分细则尚不可用；项目量表仍为训练量表。
- 官方听说模拟受访问控制，只能保留链接。

### Rejected heuristics

- 不按选项长度、答案位置、原词复现、首尾句、绝对词猜答案；题先只保留为个人 A/B 选择。
- 不采用逗号或后缀算法、中文逐字直译、固定搭配即答案、只看局部窗口、感情色彩或高频词猜完形。
- 不使用万能整篇模板，也不把训练量表换算成官方分数。

### Conditions blocking VALIDATED-SH

1. 逐份核验可合法使用的上海正式题面、来源身份和权威答案。
2. 按完整篇章或整卷划分开发、调优和冻结验证组。
3. 在查看冻结结果前登记最小样本、效果阈值、伤害阈值和撤回条件。
4. 完成双人独立标注、分歧记录和人工最终裁定；AI 不得覆盖正式答案或裁定。
5. 在延迟未见材料上验证迁移；重做已见题不计入迁移。
6. 每条待升级规则均登记冻结验证 ID、反例、适用/不适用边界和回退。
7. 重新运行内容校验与全套测试，且总体或分任务伤害均不超过预先登记的阈值。

### Gate

- `python3 -m compileall -q stumax_os scripts tests`
- `python3 scripts/validate_content.py`
- `python3 scripts/audit_release.py`
- `python3 -m unittest discover -s tests -v`
- `python3 scripts/summarize_attempts.py templates/attempts.csv`
- `python3 scripts/summarize_subjective.py templates/subjective-reviews.csv`
- `git diff --check`
- `git status --short`

## 2027.0.3-PROVISIONAL - 2026-07-29

### Available now

- 发布概要写作七条规则、任务地图、完整 SOP、53 行速查卡和忠实度/未见迁移训练闭环；
- 发布中译英七条规则、八类错误地图、意义块到双轨核查 SOP、57 行速查卡和可接受变体训练；
- 发布情境写作八条规则、九类任务地图、任务优先 SOP、62 行速查卡和计划稿/初稿/修订稿闭环；
- 新增三个非官方训练量表，以及带量表版本、训练来源、双评原始分歧和裁决状态的主观反馈汇总；
- README 与系统地图现在可直接进入六个 `AVAILABLE` 模块。

### Still planned

- 2025 后听说稳定能力层、年度任务配置和材料准入说明；
- 个人整卷时间预算、停损、检查和两次机会决策；
- 完整诊断/日周/十二周/考试日导航与全系统发布审计。

### Evidence and scoring boundaries

- 三个生产性模块保持 `PROVISIONAL`；2027 题面、内部赋分和官方评分量表尚未确认。
- 项目量表均为 `official: false`、`official_score_conversion: null`；AI 只能作第二意见。
- 概要不采用逐句删词，翻译不采用自动逐字对应，写作不采用万能整篇模板或高级词数量代理。
- 重要主观样本建议盲法双评，原始分歧不被平均数覆盖；单评样本保持未裁决。

### Gate

- `python3 -m compileall -q stumax_os scripts tests`
- `python3 scripts/validate_content.py`
- `python3 -m unittest discover -s tests -v`
- `python3 scripts/summarize_attempts.py templates/attempts.csv`
- `python3 scripts/summarize_subjective.py templates/subjective-reviews.csv`
- `git diff --check`

## 2027.0.2-PROVISIONAL - 2026-07-29

### Available now

- 新增统一八模块注册表、通用规则校验和跨模块作答日志；
- 发布语言运用能力地图、八条规则、238 行小白 SOP、92 行速查卡和未见语篇训练闭环；
- 发布完形任务地图、七条规则、最小充分语境 SOP、77 行速查卡和证据层级训练闭环；
- 阅读模块保持原路径和旧 CSV 兼容；统一汇总增加模块指标、延迟未见迁移、高信心错误和数据质量提示；
- 新增语法词汇/完形及后续生产性任务、听说、整卷的两份 L3 证据报告。

### Still planned

- 概要、翻译、情境写作及训练量表；
- 听说任务版本层、整卷与两次机会策略；
- 完整诊断路径、12 周路径、考试日卡和最终发布审计。

### Evidence status and limitations

- 2027 结构、笔试内部赋分、主观题官方量表和听说任务仍未确认。
- 新规则均为 `PROVISIONAL`；语言操作顺序和完形逐级扩窗是待上海冻结集验证的条件流程。
- 研究来源以 link-only 元数据登记；研究证据不自动等同上海考题实验。
- 已明确拒绝逗号/后缀算法、中文直译裁决、固定搭配即答案、只看左右、感情色彩和高频词猜测。

### Gate

- `python3 scripts/validate_content.py`
- `python3 -m unittest discover -s tests -v`
- `python3 scripts/summarize_attempts.py templates/attempts.csv`
- `git diff --check`

## 2027.0.1-PROVISIONAL - 2026-07-28

### Available now

- 2027 上海高考英语考试地图，以 2026 官方结构作临时基线；
- 八类阅读任务、八个错误阶段和六条可追溯阅读规则；
- 小白版 SOP、35 行执行速查卡和个人阅读顺序 A/B 协议；
- 来源、案例、规则成熟度和版权边界自动校验；
- 作答 CSV、正确率/迁移/高信心错误/中位用时汇总与训练闭环。

### Evidence status

- 发布状态为 `PROVISIONAL`，不是上海市教育考试院官方手册，也不是 `VALIDATED-SH`。
- 2026 的总分、两次机会、成绩选取、笔试/听说分值和时长均指向 `SHEDU-GAOKAO-2026` 或 `SHMEEA-SPRING-2026`。
- 2027 结构尚未确认；`data/exams/2027.json` 将全部结构字段列入重新确认清单。
- 六条规则均公开适用范围、不适用范围、回退动作、状态和来源；没有规则标记为 `VALIDATED-SH`。
- 当前公开案例只登记历史官方页面元数据，保持 `UNANALYSED`，不镜像完整题面或答案。

### Known limitations

- 尚无满足授权、正式题面、正式答案、重复分组和人工裁定要求的上海冻结验证集。
- 官方考后点评只能支持能力方向观察，不能还原完整卷、答案或评分细则。
- 当前指标不自动按题型或错因分组，也不验证输入 CSV 的数值范围；使用者需按模板录入并人工核查。
- 题先和文先没有通用优胜者，只能用个人未见、匹配完整篇章做限时 A/B 测试。
- 该试点只覆盖阅读；语法词汇、完形、概要、翻译、写作和听说需要独立规格。

### Conditions for VALIDATED-SH

1. 对每份上海正式考试材料分别核验合法访问、题面来源和答案来源。
2. 按完整篇章或整卷完成重复分组，并分配开发、调优和冻结验证组。
3. 查看冻结结果前写定最小样本、效果阈值、伤害阈值和撤回条件。
4. 完成双人独立标注、分歧记录和人工最终裁定；AI 不得覆盖正式答案或裁定。
5. 在延迟、未见篇章上验证迁移；重做已见题不能计入迁移。
6. 每条待升级规则都有冻结验证 ID、反例记录、适用/不适用范围和回退动作。
7. 发布前重新运行内容校验与全套测试，且不存在超过阈值的总体或分题型伤害。

### Withdrawn or rejected heuristics

以下表面规律被撤回为通用规则：按选项长度猜答案、按答案位置分布猜答案、看到原词复现就选、只看首尾句判断主旨、看到绝对词就排除。题先也不作为统一默认；它与文先都只保留为个人 A/B 选择。

### Release audit

- [x] 官方数字均有来源 ID，2027 临时状态和 2026 基线清晰可见。
- [x] 六条规则均含适用、不适用、回退、状态与来源，SOP 和速查卡使用同一组规则 ID。
- [x] 稳定规则的 `student_action` 不含禁止的绝对化措辞。
- [x] 公开案例不复制完整受版权保护内容，私有材料目录已验证为 Git 忽略。
- [x] 作答日志区分已见订正与延迟未见迁移。
- [x] 没有规则在缺少冻结验证记录时标为 `VALIDATED-SH`。
