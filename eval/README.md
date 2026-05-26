# Nexconn Chat Skill 自动化评估

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 设置 API Key
export ANTHROPIC_API_KEY="your-key-here"

# 3. 运行评估（全量）
python scripts/run_eval.py

# 4. AI 打分
python scripts/score_eval.py --input results/run_XXXXXX.json

# 5. 生成报告
python scripts/report.py --input results/run_XXXXXX.scored.json
```

## 目录结构

```
eval/
├── config.json          # 评估配置（模型、分组、维度定义）
├── requirements.txt     # Python 依赖
├── test-cases.md        # 场景设计文档（人读）
├── cases/
│   └── cases.json       # 结构化测试用例（机读）
├── scripts/
│   ├── run_eval.py      # Step 1: 批量跑 prompt，收集输出
│   ├── score_eval.py    # Step 2: AI 评委打分
│   └── report.py        # Step 3: 生成 AB 对比报告
└── results/             # 输出目录（自动生成）
```

## 常用命令

```bash
# 只跑部分 case
python scripts/run_eval.py --cases CASE-01 CASE-02 CASE-03

# 只跑 A 组（有 skill）
python scripts/run_eval.py --group A

# 每个 case 跑 5 次（覆盖 config 中的 3 次）
python scripts/run_eval.py --runs 5
```

## 流程说明

```
cases.json → run_eval.py → run_XXXX.json → score_eval.py → run_XXXX.scored.json → report.py → 报告
```

每个 case 在 A/B 两组各跑 N 次，AI 评委逐条打分，最终生成对比报告。
