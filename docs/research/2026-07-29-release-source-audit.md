# 上海高考英语操作系统发布来源复核

- 复核日期：2026-07-29（Asia/Shanghai）
- 复核提交：`78bfb7c`
- 复核范围：来源注册表、规则证据合同、2027 考试基线、学生手册和发布清单
- 决定：**READY FOR PROVISIONAL RELEASE**
- 发现计数：**0 Critical，0 Important，0 Minor**

这个决定只表示当前仓库的来源身份、证据等级和公开措辞满足
`2027.1.0-PROVISIONAL` 发布边界。它不表示本系统是官方教材，不表示规则已经达到
`VALIDATED-SH`，也不表示 2027 考试结构、评分或任务细节已经确认。

## 复核方法

本次复核刷新并复用以下既有报告，不重复制造第二套证据体系：

- [官方来源与证据边界](2026-07-28-official-sources.md)
- [考试语料与版权边界](2026-07-28-exam-corpus.md)
- [方法证据与验证协议](2026-07-28-methods-validation.md)
- [语法词汇语篇与完形](2026-07-29-language-use-cloze.md)
- [生产性任务、听说与整卷](2026-07-29-productive-listening-full-paper.md)

复核动作包括：

1. 检查全部 34 条注册来源的 URL、分层、用途、许可和再分发字段；
2. 重新访问 10 个官方或政府页面，均在跟随跳转后返回 HTTP 200；
3. 重新解析 24 个 DOI 的 Crossref 元数据，24 个 DOI 身份全部匹配，题名、容器和出版商可对应注册记录；
4. 对所有八个规则文件检查整条操作规则的证据标签和逐来源 `evidence_basis`；
5. 重新运行来源、规则、考试年份、学生数值默认和发布清单的负向契约测试。

部分 Wiley、APA、Oxford 和 Taylor & Francis 落地页对自动客户端返回 HTTP 403。
这些 DOI 已先成功解析到正确作品，且 Crossref 内容协商返回匹配元数据，因此记录为出版商访问限制，
不误报为失效 DOI，也不据此取得或复制受限全文。

## 旧审计问题关闭表

| 旧问题 | 修复后的事实 | 自动门禁 |
|---|---|---|
| 24 条研究来源误用 B/C 层 | 全部 `RESEARCH-*` 为 D 层且 `paper_status: research_only` | `test_research_sources_use_research_tier_and_canonical_venue`、`test_research_source_metadata_contract_is_enforced` |
| 听说模拟公告被提升为 A1 | `SHMEEA-SPEAKING-2026` 为 A2，只支持模拟入口、访问条件和非正式分边界 | `test_simulation_notice_remains_observational_context` |
| `publisher` 混入期刊名 | 研究记录拆分 canonical `publisher` 与 `venue`；Nation 章节题名、书名和 DOI 已归一 | `test_research_sources_use_research_tier_and_canonical_venue` |
| 整条操作规则滥用 `OFFICIAL-*` | 学生操作规则只保留 `HYPOTHESIS` 及有对应研究时的 `RESEARCH-SUPPORTED`；官方背景按来源保存在 `evidence_basis` | `test_repository_operational_hypotheses_do_not_claim_official_action_labels`、`test_hypothesis_label_cannot_apply_to_the_same_whole_rule_as_official` |
| 2027 清单漏掉成绩选取规则 | `score_selection` 已加入 `requires_2027_confirmation` | `test_target_exam_reconfirms_score_selection` |
| 完形最小充分语境被写成定律 | 正文改为待验证诊断单位，并在同句标记 `HYPOTHESIS` 和回退条件 | `test_cloze_map_marks_minimum_context_as_project_hypothesis` |
| Nation 章节元数据不规范 | 题名为 `Knowing a word`，容器为 `Learning Vocabulary in Another Language`，使用 canonical DOI | `test_research_sources_use_research_tier_and_canonical_venue` |
| 训练分钟与 3-5 份阈值缺少局部限定 | 所有相关数值在标题或相邻句标为可选项目起点和 `HYPOTHESIS`，明确无最优性或提分保证 | `test_student_facing_numeric_defaults_are_locally_marked_hypotheses` |

## 当前可支持的结论

- 2026 总分、笔试/听说拆分、时长、两次机会和成绩选取仅作为 2026 官方基线；
  `data/exams/2027.json` 将这些字段全部列入 2027 重新确认清单。
- 2025+ 听说结构与历史材料隔离；未知的 2027 任务、题数、提示、重放、导航、笔记和评分字段保持未知。
- 所有公开规则均为 `PROVISIONAL`。研究证据支持一般机制时仍不等于完成上海正式卷验证。
- 三份主观题量表固定为 `training_only`，`official_score_conversion` 为 `null`；AI 只能作第二意见。
- 34 条来源均为 `link_only`；公开仓库不保存未知许可的完整试卷、音频、答案或商业解析。

## 仍然存在的外部阻断条件

以下项目不是本次审计遗漏，而是升级到 `VALIDATED-SH` 前必须满足的外部条件：

1. 等待并登记 2027 官方考务、时长、机会、任务结构和评分细节；
2. 合法取得并逐份核验上海正式题面、来源身份和权威答案；
3. 按完整篇章或整卷建立互不泄漏的开发、调优和冻结验证组；
4. 在查看冻结结果前登记样本、效果阈值、伤害阈值和撤回条件；
5. 完成双人独立标注、分歧记录和人工最终裁定；
6. 在延迟未见材料上证明迁移，并为每条升级规则登记冻结验证 ID 和反例。

缺少任一项时，公开规则继续保持 `PROVISIONAL`，不能声称“上海已验证”或“保证不出错”。

## 主要复核来源

- [上海市教育委员会：2026 年普通高校考试招生工作办法](https://edu.sh.gov.cn/xxgk2_zdgz_rxgkyzs_04/20260421/b3b06847c5654c53a1167208210430a0.html)
- [上海市教育考试院：2026 年春季考试招生实施办法](https://www.shmeea.edu.cn/page/06300/20251118/19864.html)
- [上海市教育考试院：2026 年春考英语科目命题思路](https://www.shmeea.edu.cn/page/02300/20260104/19984.html)
- [上海市教育考试院：2025 年秋考英语科目评析](https://www.shmeea.edu.cn/page/02200/20250609/19465.html)
- [上海市教育考试院：2026 年听说测试在线模拟说明](https://www.shmeea.edu.cn/page/02300/20251208/19926.html)
- [Crossref REST API](https://api.crossref.org/works)
- [Nation, Knowing a word](https://doi.org/10.1017/9781009093873.003)

全部研究 DOI、官方页面和版权来源的 canonical URL 见
`data/sources/sources.json`；本报告不镜像其正文。
