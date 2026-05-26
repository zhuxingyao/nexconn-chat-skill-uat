#!/usr/bin/env python3
"""
Nexconn Chat Skill 评估报告生成器
用法: python report.py --input results/run_XXXXXX.scored.json
"""

import json
import argparse
from pathlib import Path
from collections import defaultdict


def compute_stats(scores_list):
    """计算平均分和标准差"""
    if not scores_list:
        return {"avg": 0, "std": 0, "count": 0}
    avg = sum(scores_list) / len(scores_list)
    variance = sum((s - avg) ** 2 for s in scores_list) / len(scores_list)
    return {"avg": round(avg, 2), "std": round(variance ** 0.5, 2), "count": len(scores_list)}


def generate_report(scored_results):
    """生成对比报告"""
    by_group = defaultdict(list)
    by_case = defaultdict(lambda: defaultdict(list))

    for r in scored_results:
        if "scores" not in r or "error" in r.get("scores", {}):
            continue
        group = r["group"]
        case_id = r["case_id"]
        by_group[group].append(r)
        by_case[case_id][group].append(r)

    report_lines = []
    report_lines.append("# Nexconn Chat Skill 评估报告\n")
    report_lines.append(f"总样本数: {len(scored_results)}\n")

    report_lines.append("\n## 1. 总体对比（A组 vs B组）\n")
    report_lines.append("| 维度 | A组(with skill) | B组(without skill) | 差值 |")
    report_lines.append("|------|----------------|-------------------|------|")

    dim_scores = {"A": defaultdict(list), "B": defaultdict(list)}
    for r in scored_results:
        scores = r.get("scores", {}).get("scores", {})
        for dim, info in scores.items():
            if isinstance(info, dict) and "score" in info:
                dim_scores[r["group"]][dim].append(info["score"])

    for dim in sorted(set(list(dim_scores["A"].keys()) + list(dim_scores["B"].keys()))):
        a_stats = compute_stats(dim_scores["A"].get(dim, []))
        b_stats = compute_stats(dim_scores["B"].get(dim, []))
        diff = round(a_stats["avg"] - b_stats["avg"], 2)
        sign = "+" if diff > 0 else ""
        report_lines.append(
            f"| {dim} | {a_stats['avg']}±{a_stats['std']} | "
            f"{b_stats['avg']}±{b_stats['std']} | {sign}{diff} |"
        )

    report_lines.append("\n## 2. 逐 Case 对比\n")
    report_lines.append("| Case ID | 名称 | A组均分 | B组均分 | 增益 | 稳定性(A组std) |")
    report_lines.append("|---------|------|---------|---------|------|---------------|")

    cases_path = Path(__file__).parent.parent / "cases" / "cases.json"
    with open(cases_path) as f:
        cases_map = {c["id"]: c for c in json.load(f)["cases"]}

    for case_id in sorted(by_case.keys()):
        groups = by_case[case_id]
        case_name = cases_map.get(case_id, {}).get("name", case_id)

        a_all_scores = []
        b_all_scores = []
        for r in groups.get("A", []):
            scores = r.get("scores", {}).get("scores", {})
            for info in scores.values():
                if isinstance(info, dict) and "score" in info:
                    a_all_scores.append(info["score"])
        for r in groups.get("B", []):
            scores = r.get("scores", {}).get("scores", {})
            for info in scores.values():
                if isinstance(info, dict) and "score" in info:
                    b_all_scores.append(info["score"])

        a_stats = compute_stats(a_all_scores)
        b_stats = compute_stats(b_all_scores)
        diff = round(a_stats["avg"] - b_stats["avg"], 2)
        sign = "+" if diff > 0 else ""
        report_lines.append(
            f"| {case_id} | {case_name} | {a_stats['avg']} | "
            f"{b_stats['avg']} | {sign}{diff} | {a_stats['std']} |"
        )

    report_lines.append("\n## 3. 结论\n")
    a_total = [s for dim_list in dim_scores["A"].values() for s in dim_list]
    b_total = [s for dim_list in dim_scores["B"].values() for s in dim_list]
    a_avg = compute_stats(a_total)
    b_avg = compute_stats(b_total)
    report_lines.append(f"- A组(with skill) 总均分: **{a_avg['avg']}** (std: {a_avg['std']})")
    report_lines.append(f"- B组(without skill) 总均分: **{b_avg['avg']}** (std: {b_avg['std']})")
    report_lines.append(f"- Skill 增益: **{round(a_avg['avg'] - b_avg['avg'], 2)}** 分")

    return "\n".join(report_lines)


def main():
    parser = argparse.ArgumentParser(description="评估报告生成器")
    parser.add_argument("--input", required=True, help="scored JSON 文件路径")
    args = parser.parse_args()

    with open(args.input) as f:
        scored_results = json.load(f)

    report = generate_report(scored_results)

    output_path = Path(args.input).with_suffix(".report.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)
    print(f"\n报告已保存: {output_path}")


if __name__ == "__main__":
    main()
