# Stumax：上海高考英语解题操作系统

本仓库把“来源、规则、案例、训练记录和版本状态”分开管理。当前发布为 `2027.1.0-PROVISIONAL`：语法词汇语篇、完形、阅读、概要写作、中译英、情境写作、听说稳定能力层和整卷模块八个 `AVAILABLE` 模块可以直接使用。整卷的计时、顺序和停损仅是个人测量默认；2027 两次机会仍待官方确认。它不是官方教材，也不承诺零错误；它让每条建议都能追溯、反驳、测试和撤回。

## 立即使用

1. 先读[考试地图](docs/handbook/2027/00-exam-map.md)和[系统导航](docs/handbook/2027/01-system-map.md)，确认哪些结构只是 2026 临时基线。
2. 从零开始时按[首次诊断](docs/handbook/2027/02-diagnostic-start.md)选择一个主要错误阶段，再进入[每日与每周循环](docs/handbook/2027/03-daily-weekly-cycle.md)。阶段安排见[十二周可调整路径](docs/handbook/2027/04-twelve-week-path.md)，临场只看[考试日操作与回退](docs/handbook/2027/05-exam-day.md)。
3. 只选一个主模块开始：
   - 阅读：[速查卡](docs/handbook/2027/reading/03-quick-card.md) / [完整 SOP](docs/handbook/2027/reading/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/reading/04-training-loop.md)
   - 语法词汇语篇：[速查卡](docs/handbook/2027/language-use/03-quick-card.md) / [完整 SOP](docs/handbook/2027/language-use/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/language-use/04-training-loop.md)
   - 完形：[速查卡](docs/handbook/2027/cloze/03-quick-card.md) / [完整 SOP](docs/handbook/2027/cloze/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/cloze/04-training-loop.md)
   - 概要写作：[速查卡](docs/handbook/2027/summary/03-quick-card.md) / [完整 SOP](docs/handbook/2027/summary/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/summary/04-training-loop.md)
   - 中译英：[速查卡](docs/handbook/2027/translation/03-quick-card.md) / [完整 SOP](docs/handbook/2027/translation/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/translation/04-training-loop.md)
   - 情境写作：[速查卡](docs/handbook/2027/writing/03-quick-card.md) / [完整 SOP](docs/handbook/2027/writing/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/writing/04-training-loop.md)
   - 听说：[速查卡](docs/handbook/2027/listening-speaking/03-quick-card.md) / [完整 SOP](docs/handbook/2027/listening-speaking/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/listening-speaking/04-training-loop.md)
   - 整卷计时与两次机会：[速查卡](docs/handbook/2027/full-paper/03-quick-card.md) / [完整 SOP](docs/handbook/2027/full-paper/02-sop-beginner.md) / [训练闭环](docs/handbook/2027/full-paper/04-training-loop.md)
4. 用 [`templates/attempts.csv`](templates/attempts.csv) 记录首次答案、用时、信心、证据层级和最早错误阶段。旧阅读日志仍兼容。
5. 概要、翻译和写作用 [`templates/subjective-reviews.csv`](templates/subjective-reviews.csv) 保留量表版本、双评与分歧；先读[主观题校准协议](docs/validation/subjective-scoring.md)。
6. 运行 `python3 scripts/summarize_attempts.py templates/attempts.csv` 查看按模块指标；只有 `validation_eligible_*` 使用正式答案或有记录的人工作答裁定，第三方答案单列为练习指标，未知答案不进入正确率。运行 `python3 scripts/summarize_subjective.py templates/subjective-reviews.csv` 查看训练维度与未裁决分歧。
7. 整卷训练用 [`templates/full-paper-budget.csv`](templates/full-paper-budget.csv) 记录个人预算与实际表现；不把内部模块分值、个人秒数或两次机会推测写成官方事实。
8. 信任任何修改版本前，在仓库根目录运行 `python3 scripts/validate_content.py` 和全套测试。

## 三种规则状态

- `PROVISIONAL`：可试用、有来源边界，但还没有通过上海正式试题冻结验证集；当前所有公开规则都在这里。
- `VALIDATED-SH`：必须有合法可用的上海正式考试材料、冻结验证记录和人工裁定，且达到预先规定的效果与伤害阈值。
- `PERSONALIZED`：用你的未见、延迟训练数据调整出的个人参数或流程；只对你有效，不能冒充上海通用规律。

## 信任边界

- 官方来源记录在 `data/sources/sources.json`，考试结构记录在 `data/exams/2027.json`。
- 公开仓库只保存链接、元数据、必要短引和原创分析；未经许可的完整试卷、音频、图片和商业解析不得提交。
- AI 可以寻找反例和检查逻辑，不能覆盖官方答案或人工裁定。
- 做过的题再答对只说明订正；迁移必须使用延迟后的未见篇章。
- 三份主观题量表均为项目训练量表，固定输出 `training_only`，没有正式分数换算。
- `VALIDATED-SH` 仍被以下条件阻止：逐份核验合法取得的上海正式题面与权威答案；按完整篇章或整卷分出开发、调优和冻结验证组；预先登记样本、效果/伤害阈值和撤回条件；完成双人独立标注、分歧记录与人工最终裁定；在延迟未见材料上验证迁移；为每条升级规则登记冻结验证 ID 和反例；并重新通过发布校验且不存在超过阈值的伤害。

## 校验

```bash
python3 scripts/validate_content.py
python3 -m unittest discover -s tests -v
python3 scripts/summarize_attempts.py templates/attempts.csv
python3 scripts/summarize_subjective.py templates/subjective-reviews.csv
```

2027 政策或新证据出现时，先更新来源注册表与考试地图，再讨论规则升级。

版本的已知限制、撤回规则和升级条件见 [`CHANGELOG.md`](CHANGELOG.md)。
