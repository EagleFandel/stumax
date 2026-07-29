# 上海高考英语 OS 系统导航

> 当前发布：`2027.1.0-PROVISIONAL`。目标为 2027 上海秋考；2026 只作临时制度基线。`AVAILABLE` 表示模块文件齐全并通过仓库契约，不表示已经达到 `VALIDATED-SH`。

## 现在从哪里开始

1. 先读[考试地图](00-exam-map.md)，不要把未确认的 2027 结构当事实。
2. 选一个当前主要错误模块，不同时重学全部模块。
3. 第一次先看速查卡；训练时按完整 SOP 留证据；做完按训练闭环复盘。
4. 用统一日志保留首次答案、信心、用时、证据和最早错误阶段。
5. 一周后用未见材料检查迁移，不用原题重做冒充掌握。

## 完整学习路径

- [首次诊断：零数据也能开始](02-diagnostic-start.md)
- [每日与每周训练循环](03-daily-weekly-cycle.md)
- [十二周可调整路径](04-twelve-week-path.md)
- [考试日操作与异常回退](05-exam-day.md)

四份路径均为 `PROVISIONAL`：它们组织训练，不预测分数，也不把十二周、题序或个人时间预算称为上海统一规定。

## AVAILABLE：现在可直接使用

### 阅读理解

- [任务与错误标签](reading/01-tagging-guide.md)
- [完整 SOP](reading/02-sop-beginner.md)
- [速查卡](reading/03-quick-card.md)
- [训练闭环](reading/04-training-loop.md)
- 状态：六条规则均为 `PROVISIONAL`；题先/文先只由个人 A/B 数据决定。

### 语法与词汇语篇

- [能力地图](language-use/01-map.md)
- [完整 SOP](language-use/02-sop-beginner.md)
- [速查卡](language-use/03-quick-card.md)
- [训练闭环](language-use/04-training-loop.md)
- 状态：八条规则均为 `PROVISIONAL`；具体顺序为 `HYPOTHESIS`，词汇研究不冒充上海直接证据。

### 完形填空

- [任务与错误地图](cloze/01-map.md)
- [完整 SOP](cloze/02-sop-beginner.md)
- [速查卡](cloze/03-quick-card.md)
- [训练闭环](cloze/04-training-loop.md)
- 状态：七条规则均为 `PROVISIONAL`；证据从局部逐级扩展，不固定窗口。

### 概要写作

- [任务与错误地图](summary/01-map.md)
- [完整 SOP](summary/02-sop-beginner.md)
- [速查卡](summary/03-quick-card.md)
- [训练闭环](summary/04-training-loop.md)
- 状态：七条规则均为 `PROVISIONAL`；训练量表非官方，不能换算正式分数，AI 只作第二意见。

### 中译英

- [任务与错误地图](translation/01-map.md)
- [完整 SOP](translation/02-sop-beginner.md)
- [速查卡](translation/03-quick-card.md)
- [训练闭环](translation/04-training-loop.md)
- 状态：七条规则均为 `PROVISIONAL`；结构只是核义后的候选，不宣称唯一标准译文或正式分数。

### 情境写作

- [任务与错误地图](writing/01-map.md)
- [完整 SOP](writing/02-sop-beginner.md)
- [速查卡](writing/03-quick-card.md)
- [训练闭环](writing/04-training-loop.md)
- 状态：八条规则均为 `PROVISIONAL`；任务完成优先于语言装饰，不提供万能整篇模板或正式分数换算。

### 听说稳定能力层

- [能力与错误地图](listening-speaking/01-map.md)
- [完整 SOP](listening-speaking/02-sop-beginner.md)
- [速查卡](listening-speaking/03-quick-card.md)
- [训练闭环](listening-speaking/04-training-loop.md)
- 状态：八条规则均为 `PROVISIONAL`；2025+ 与历史结构隔离，2027 具体任务字段保持 `UNKNOWN`，模拟等第不换算正式分。

### 整卷计时与两次机会

- [任务与决策地图](full-paper/01-map.md)
- [完整 SOP](full-paper/02-sop-beginner.md)
- [速查卡](full-paper/03-quick-card.md)
- [训练闭环](full-paper/04-training-loop.md)
- 状态：八条规则均为 `PROVISIONAL`；计时、顺序和停损仅是个人测量默认，2027 两次机会、资格与计分等待官方确认。

## 训练数据入口

- 通用模板：[`templates/attempts.csv`](../../../templates/attempts.csv)
- 旧阅读模板：[`templates/reading-attempts.csv`](../../../templates/reading-attempts.csv)
- 主观双评模板：[`templates/subjective-reviews.csv`](../../../templates/subjective-reviews.csv)
- 整卷个人预算模板：[`templates/full-paper-budget.csv`](../../../templates/full-paper-budget.csv)
- 汇总命令：`python3 scripts/summarize_attempts.py templates/attempts.csv`
- 主观汇总：`python3 scripts/summarize_subjective.py templates/subjective-reviews.csv`

汇总只描述现有数据，不预测高考分数、能力上限或人格。主观题量表只输出带版本的训练维度、原始分歧和未裁决样本，不换算官方分数。

## 什么时候停用某条规则

出现以下任一情况即暂停或降级：可靠正式答案反例、来源无法核验、只在已见题有效、迁移表现下降、高信心错误增加、完成率受损、2027 官方文件冲突。以官方材料为准，保留反例和旧版本，不静默改写历史。
