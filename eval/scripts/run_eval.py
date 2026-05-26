#!/usr/bin/env python3
"""
Nexconn Chat Skill 自动化评估 Runner
用法: python run_eval.py [--cases CASE_ID...] [--group A|B|all] [--runs N]
"""

import json
import os
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime

try:
    import anthropic
except ImportError:
    print("请先安装 anthropic SDK: pip install anthropic")
    sys.exit(1)


def load_config():
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path) as f:
        return json.load(f)


def load_cases(config, case_ids=None):
    cases_path = Path(__file__).parent.parent / config["cases_path"]
    with open(cases_path) as f:
        data = json.load(f)
    cases = data["cases"]
    if case_ids:
        cases = [c for c in cases if c["id"] in case_ids]
    return cases


def load_skill_context(config):
    """加载 skill 内容作为 system prompt 的一部分"""
    skill_path = Path(__file__).parent.parent / config["skill_path"] / "SKILL.md"
    if skill_path.exists():
        return skill_path.read_text()
    return ""


def build_system_prompt(config, group_key):
    """根据分组构建 system prompt"""
    group = config["groups"][group_key]
    base = group["system_prompt_prefix"]
    if group["include_skill"]:
        skill_content = load_skill_context(config)
        return f"{base}\n\n<skill>\n{skill_content}\n</skill>"
    return base


def run_single(client, config, case, group_key):
    """执行单次测试"""
    group = config["groups"][group_key]
    skill_context = ""
    if group["include_skill"]:
        skill_context = f"\n\n<skill>\n{load_skill_context(config)}\n</skill>\n\n"

    user_text = f"{skill_context}用户问题：{case['prompt']}"
    system_prompt = group["system_prompt_prefix"]

    for attempt in range(2):
        messages = [{"role": "user", "content": user_text}]
        if attempt > 0:
            messages = [
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": "我来直接回答这个问题：\n\n"},
            ]

        response = client.messages.create(
            model=config["model"],
            max_tokens=4096,
            system=system_prompt,
            messages=messages,
        )

        output_parts = []
        has_text = False
        for block in response.content:
            if hasattr(block, "text"):
                output_parts.append(block.text)
                has_text = True

        if has_text:
            break
        if attempt == 0:
            print(f"    (模型返回 tool_use，重试中...)")

    if not has_text:
        for block in response.content:
            if block.type == "tool_use":
                output_parts.append(f"[tool_use: {block.name}]")

    output = "\n".join(output_parts)
    if not has_text:
        output = "[NO_TEXT_OUTPUT] " + output

    return {
        "case_id": case["id"],
        "group": group_key,
        "timestamp": datetime.now().isoformat(),
        "input": case["prompt"],
        "output": "\n".join(output_parts),
        "usage": {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        },
    }


def create_client():
    """创建 Anthropic client，兼容本地环境变量配置"""
    api_key = os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY")
    base_url = os.environ.get("ANTHROPIC_BASE_URL")

    if not api_key:
        print("错误: 请设置 ANTHROPIC_AUTH_TOKEN 或 ANTHROPIC_API_KEY 环境变量")
        sys.exit(1)

    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url

    print(f"API 地址: {base_url or 'https://api.anthropic.com'}")
    return anthropic.Anthropic(**kwargs)


def run_eval(config, cases, groups, runs_per_case):
    """主评估循环"""
    client = create_client()
    results = []
    total = len(cases) * len(groups) * runs_per_case
    current = 0

    for case in cases:
        for group_key in groups:
            for run_idx in range(runs_per_case):
                current += 1
                print(f"[{current}/{total}] {case['id']} | 组{group_key} | 第{run_idx+1}次")
                try:
                    result = run_single(client, config, case, group_key)
                    result["run_index"] = run_idx
                    results.append(result)
                except Exception as e:
                    print(f"  错误: {e}")
                    results.append({
                        "case_id": case["id"],
                        "group": group_key,
                        "run_index": run_idx,
                        "error": str(e),
                    })
                time.sleep(1)

    return results


def save_results(results, config):
    """保存结果到 JSON 文件"""
    results_dir = Path(__file__).parent.parent / config["results_path"]
    results_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = results_dir / f"run_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n结果已保存: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Nexconn Chat Skill 评估 Runner")
    parser.add_argument("--cases", nargs="*", help="指定 case ID，如 CASE-01 CASE-02")
    parser.add_argument("--group", choices=["A", "B", "all"], default="all", help="测试组")
    parser.add_argument("--runs", type=int, help="每个 case 跑几次（覆盖 config）")
    args = parser.parse_args()

    config = load_config()
    cases = load_cases(config, args.cases)
    groups = ["A", "B"] if args.group == "all" else [args.group]
    runs = args.runs or config["runs_per_case"]

    print(f"评估配置: {len(cases)} cases × {len(groups)} groups × {runs} runs = {len(cases)*len(groups)*runs} 次")
    print(f"模型: {config['model']}")
    print("-" * 50)

    results = run_eval(config, cases, groups, runs)
    output_path = save_results(results, config)

    print(f"\n下一步: python score_eval.py --input {output_path}")


if __name__ == "__main__":
    main()
