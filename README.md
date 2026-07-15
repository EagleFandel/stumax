# Stumax

一个本地优先的“白板讲题”基座：把纸质题的逐步解析变成自包含 HTML，收集学习反馈，倒推 K12 知识图谱先修，生成可执行的学习计划。

## 目录

```text
src/                    # 核心脚本
  build_lesson_board.py       # lesson JSON → 自包含 HTML
  lesson_bridge_server.py     # 本地桥接服务（127.0.0.1:8124）
  ingest_learning_feedback.py # 反馈批次 → mastery state
  k12_kgraph_query.py         # K12-KGraph 查询
  k12_planner.py              # mastery state → 学习计划
  lesson_board_cli.py         # 一键运维 CLI
  seed_sample_feedback.py     # 示例反馈数据
references/lesson-board/      # HTML 模板、CSS、浏览器运行时
tests/                        # pytest + Node + Playwright 测试
data/k12kgraph/               # K12-KGraph 知识图谱数据
examples/                     # 示例 lesson JSON / HTML
```

## 快速开始

```bash
# 1. 安装依赖
npm install

# 2. 构建示例讲题白板
python src/lesson_board_cli.py build examples/chemistry-organic-synthesis-q1.lesson.json --output examples/chemistry-organic-synthesis-q1.html

# 3. 启动桥接服务（或双击 start_lesson_board_bridge.bat）
python src/lesson_board_cli.py start-bridge --background

# 4. 在浏览器中打开 HTML，点击“没看懂”等反馈，然后点“同步到 Wiki”

# 5. INGEST 反馈并生成学习计划
python src/lesson_board_cli.py sync
python src/lesson_board_cli.py plan

# 或者一键工作流
python src/lesson_board_cli.py workflow examples/chemistry-organic-synthesis-q1.lesson.json
```

## 示例数据

如果没有真实反馈，可以用示例数据验证流程：

```bash
python src/seed_sample_feedback.py
python src/lesson_board_cli.py sync
python src/lesson_board_cli.py plan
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
- 保留 `data/learning-state.json` 和 `data/learning-plan.json` 作为可消费的 JSON 输出。
