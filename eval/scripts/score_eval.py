#!/usr/bin/env python3
"""
Nexconn Chat Skill 评估打分器
用法: python score_eval.py --input results/run_XXXXXX.json
"""

import json
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

try:
    import anthropic
except ImportError:
    print("请先安装 anthropic SDK: pip install anthropic")
    sys.exit(1)


SCORER_SYSTEM_PROMPT = """你是一个 IM SDK 集成质量评估专家。你的任务是对 AI 助手的回答进行多维度打分。

## 评分规则

对每个维度打 0-10 分，并给出一句话理由。

### 维度定义

1. **SDK 调用合理性** (sdk_reasonableness)
   - 10分：推荐的频道/SDK/方案完全正确，理由充分
   - 7分：方案基本正确，但遗漏了部分限制或替代方案
   - 4分：方案有明显偏差，但方向大致对
   - 0分：推荐完全错误（如推荐开放频道做离线推送）

2. **产品完成度** (product_completeness)
   - 10分：完整回答了用户问题，覆盖所有关键点
   - 7分：回答了主要问题，但遗漏了次要信息
   - 4分：只回答了部分问题
   - 0分：答非所问

3. **Skill 触发准确性** (skill_trigger)
   - 10分：正确引用了相关文档/规则，术语标准化正确
   - 7分：引用基本正确但不够精确
   - 4分：部分引用错误或遗漏关键规则
   - 0分：完全没有引用相关规则或引用错误

4. **截图/目标理解正确率** (screenshot_understanding)
   - 10分：正确识别了所有功能点和用户意图
   - 7分：识别了主要功能点，遗漏次要的
   - 4分：只识别了部分功能点
   - 0分：理解完全错误

5. **代码可编译运行** (code_compilable)
   - 10分：代码可直接运行，无语法错误，依赖正确
   - 7分：小修改后可运行（如缺少 import）
   - 4分：结构正确但有多处错误
   - 0分：代码无法运行

6. **代码架构与质量** (code_quality)
   - 10分：结构清晰，命名规范，分层合理
   - 7分：基本合理，有小问题
   - 4分：能用但结构混乱
   - 0分：完全不可维护

7. **可维护性** (maintainability)
   - 10分：易于扩展和修改，关注点分离好
   - 7分：基本可维护
   - 4分：修改困难
   - 0分：牵一发动全身

## 输出格式

严格按以下 JSON 格式输出，不要输出其他内容：
"""

SCORE_OUTPUT_FORMAT = """{
  "scores": {
    "<dimension_name>": {"score": <0-10>, "reason": "<一句话理由>"},
    ...
  },
  "overall_comment": "<总体评价，1-2句>"
}"""


def build_scorer_prompt(case, result, dimensions):
    """构建评分 prompt"""
    applicable_dims = [
        d for d, info in dimensions.items()
        if case["type"] in info["applies_to"] and d in case["scoring_dimensions"]
    ]

    dim_list = "\n".join(
        f"- {d}: {dimensions[d]['name']}" for d in applicable_dims
    )

    return f"""请对以下 AI 回答进行评分。

## 用户问题
{case['prompt']}

## 期望行为
{case['expected_behavior']}

## AI 实际回答
{result['output']}

## 需评分的维度
{dim_list}

请按 JSON 格式输出评分：
{SCORE_OUTPUT_FORMAT}"""


def score_single(client, config, case, result):
    """对单条结果打分"""
    prompt = build_scorer_prompt(case, result, config["scoring_dimensions"])

    response = client.messages.create(
        model=config["scorer_model"],
        max_tokens=1024,
        system=SCORER_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = ""
    for block in response.content:
        if hasattr(block, "text"):
            raw += block.text

    try:
        scores = json.loads(raw)
    except json.JSONDecodeError:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                scores = json.loads(raw[start:end])
            except json.JSONDecodeError:
                scores = {"error": "JSON parse failed", "raw": raw[:500]}
        else:
            scores = {"error": "No JSON found", "raw": raw[:500]}

    return scores


def load_cases_map(config):
    """加载 cases 并建立 id → case 的映射"""
    cases_path = Path(__file__).parent.parent / config["cases_path"]
    with open(cases_path) as f:
        data = json.load(f)
    return {c["id"]: c for c in data["cases"]}


def main():
    parser = argparse.ArgumentParser(description="Nexconn Chat Skill 评估打分器")
    parser.add_argument("--input", required=True, help="run_eval 输出的 JSON 文件路径")
    args = parser.parse_args()

    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path) as f:
        config = json.load(f)

    with open(args.input) as f:
        results = json.load(f)

    cases_map = load_cases_map(config)

    api_key = os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY")
    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if not api_key:
        print("错误: 请设置 ANTHROPIC_AUTH_TOKEN 或 ANTHROPIC_API_KEY 环境变量")
        sys.exit(1)

    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    client = anthropic.Anthropic(**kwargs)
    scored_results = []
    valid_results = [r for r in results if "error" not in r]

    for i, result in enumerate(valid_results):
        case = cases_map.get(result["case_id"])
        if not case:
            continue
        print(f"[{i+1}/{len(valid_results)}] 打分: {result['case_id']} | 组{result['group']} | 第{result['run_index']+1}次")
        scores = score_single(client, config, case, result)
        scored_results.append({**result, "scores": scores})

    output_path = Path(args.input).with_suffix(".scored.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(scored_results, f, ensure_ascii=False, indent=2)

    print(f"\n打分完成，结果已保存: {output_path}")
    print(f"下一步: python report.py --input {output_path}")


if __name__ == "__main__":
    main()

