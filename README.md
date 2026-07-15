# Stumax

一个本地优先的“白板讲题”基座：把纸质题的逐步解析变成自包含 HTML，收集学习反馈，倒推 K12 知识图谱先修，生成可执行的学习计划。

支持学科：数学、物理、化学、生物（有 K12-KGraph 先修链），以及语文、英语、政治（简化 planner，只根据 mastery state 生成 P0/P2 任务）。

## 目录

```text
src/                    # 核心脚本
  build_lesson_board.py       # lesson JSON → 自包含 HTML
  lesson_bridge_server.py     # 本地桥接服务（127.0.0.1:8124）
  ingest_learning_feedback.py # 反馈批次 → mastery state + 多学科 plan
  k12_kgraph_query.py         # K12-KGraph 多学科查询
  k12_planner.py              # mastery state → 单学科 / 全学科学习计划
  lesson_board_cli.py         # 一键运维 CLI
  seed_sample_feedback.py     # 示例反馈数据
references/lesson-board/      # HTML 模板、CSS、浏览器运行时
tests/                        # pytest + Node + Playwright 测试
data/k12kgraph/               # K12-KGraph 知识图谱数据
examples/                     # 示例 lesson JSON / HTML（数/物/化/生/语/英/政）
```

## 学科支持

| 学科 | concept_id 前缀 | K12-KGraph 先修链 | 说明 |
|------|----------------|------------------|------|
| 数学 | `math_*` | ✅ | 加载 `data/k12kgraph/K12-KGraph_subject_specific_KG_math.json` |
| 物理 | `physics_*` | ✅ | 加载 `data/k12kgraph/K12-KGraph_subject_specific_KG_physics.json` |
| 化学 | `chemistry_*` | ✅ | 加载 `data/k12kgraph/K12-KGraph_subject_specific_KG_chemistry.json` |
| 生物 | `biology_*` | ✅ | 加载 `data/k12kgraph/K12-KGraph_subject_specific_KG_biology.json` |
| 语文 | `chinese_*` | ❌ | 简化 planner，生成 P0/P2 任务 |
| 英语 | `english_*` | ❌ | 简化 planner，生成 P0/P2 任务 |
| 政治 | `politics_*` | ❌ | 简化 planner，生成 P0/P2 任务 |

## 快速开始

```bash
# 1. 安装依赖
npm install

# 2. 构建示例讲题白板（化学）
python src/lesson_board_cli.py build examples/chemistry-organic-synthesis-q1.lesson.json --output examples/chemistry-organic-synthesis-q1.html

# 3. 启动桥接服务（或双击 start_lesson_board_bridge.bat）
python src/lesson_board_cli.py start-bridge --background

# 4. 在浏览器中打开 HTML，点击“没看懂”等反馈，然后点“同步到 Wiki”

# 5. INGEST 反馈并生成学习计划（自动按学科分组）
python src/lesson_board_cli.py sync

# 6. 查看聚合计划或单学科计划
python src/lesson_board_cli.py plan              # 所有学科
python src/lesson_board_cli.py plan --subject math
```

## 多学科示例

```bash
# 数学
python src/lesson_board_cli.py build examples/math-quadratic-function-q1.lesson.json --output examples/math-quadratic-function-q1.html

# 物理
python src/lesson_board_cli.py build examples/physics-force-analysis-q1.lesson.json --output examples/physics-force-analysis-q1.html

# 生物
python src/lesson_board_cli.py build examples/biology-cell-structure-q1.lesson.json --output examples/biology-cell-structure-q1.html

# 语文 / 英语 / 政治（无 K12 先修链，反馈后生成简化 plan）
python src/lesson_board_cli.py build examples/chinese-reading-comprehension-q1.lesson.json --output examples/chinese-reading-comprehension-q1.html
python src/lesson_board_cli.py build examples/english-reading-comprehension-q1.lesson.json --output examples/english-reading-comprehension-q1.html
python src/lesson_board_cli.py build examples/politics-economic-system-q1.lesson.json --output examples/politics-economic-system-q1.html
```

## 学习方法库

`data/study-methods.json` 维护从《高三突围》提炼的学习方法论，planner 会根据学科、优先级和反馈动作自动推荐方法：

| 场景 | 推荐方法示例 |
|---|---|
| P0 阻塞（没看懂） | 逆向重构法、高维视角 |
| P0 阻塞（自检失败） | 三色笔刷题法、复印卡片法 |
| P1 先修 | 头脑风暴构建知识网络、翻译转化思维 |
| P2 继续学习 | 秒表刷题法、循环复习、10 天 100 篇 |
| 需要方法提示 | 数学五步做题思路、英语以句子为导向学语法 |

在 lesson JSON 的 `section` 或 `question` 中可手动指定 `method` 字段，例如 `"method": "math_five_step"`。未指定时按学科和状态自动 fallback。

## 示例数据

如果没有真实反馈，可以用示例数据验证流程：

```bash
python src/seed_sample_feedback.py
python src/lesson_board_cli.py sync
python src/lesson_board_cli.py plan
```

## 每日时间块与错题本

```bash
# 根据当前 learning-plan.json 生成今日时间块表（默认 19:00–22:00）
python src/lesson_board_cli.py schedule
python src/lesson_board_cli.py schedule --start 19:00 --end 22:30 --dry-run

# 错题本管理（遗忘曲线：1/2/4/7/15/30 天）
python src/lesson_board_cli.py errors list          # 全部错题队列
python src/lesson_board_cli.py errors due           # 今日到期
python src/lesson_board_cli.py errors due --date 2026-07-20
python src/lesson_board_cli.py errors pass <concept_id>
python src/lesson_board_cli.py errors fail <concept_id>
```

## 测试

```bash
npm test              # unit + pytest
npm run test:e2e      # Playwright
```

## 与上游 study 项目的关系

Stumax 是 lesson-board 基座的独立仓库：

- 保留核心引擎：HTML 构建、反馈桥接、INGEST、K12 查询、规划器。
- 移除 wiki/outputs 报告生成（由上游项目按需渲染）。
- 保留 `data/learning-state.json`、`data/learning-plan.json` 以及 `data/learning-plan-<subject>.json` 作为可消费的 JSON 输出。
