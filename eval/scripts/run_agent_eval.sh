#!/bin/bash
# Nexconn Chat Skill - Agent 模式自动化评估
# 使用 Claude Code CLI 的 -p (print) 模式批量执行截图类 case
#
# 用法:
#   ./run_agent_eval.sh              # 跑全部 4 case × 2 组
#   ./run_agent_eval.sh --case 1     # 只跑 CASE-1
#   ./run_agent_eval.sh --group A    # 只跑 A 组
#   ./run_agent_eval.sh --runs 3     # 每组跑 3 次

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
EVAL_DIR="$SCRIPT_DIR/.."
CASES_FILE="$EVAL_DIR/cases-agent/cases.json"
SKILL_DIR="$PROJECT_ROOT/.agents/skills/nexconn-chat"
IMAGE_DIR="$PROJECT_ROOT/static/image"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_DIR="$EVAL_DIR/results/agent_${TIMESTAMP}"

# 默认参数
TARGET_CASE=""
TARGET_GROUP=""
RUNS=1

# 解析参数
while [[ $# -gt 0 ]]; do
  case $1 in
    --case) TARGET_CASE="$2"; shift 2 ;;
    --group) TARGET_GROUP="$2"; shift 2 ;;
    --runs) RUNS="$2"; shift 2 ;;
    *) echo "未知参数: $1"; exit 1 ;;
  esac
done

mkdir -p "$OUTPUT_DIR"

# 读取 skill 内容用于 A 组 system prompt
SKILL_CONTENT=$(cat "$SKILL_DIR/SKILL.md")

# A 组 system prompt: 注入 skill
SYSTEM_A="You are a Nexconn Chat integration assistant. Use the following skill context to guide your responses.

--- SKILL CONTEXT ---
${SKILL_CONTENT}
--- END SKILL CONTEXT ---

When analyzing screenshots, map UI elements to SDK capabilities. Follow the skill's rules for image analysis, brand filtering, and scope splitting."

# B 组 system prompt: 裸模型
SYSTEM_B="You are a helpful assistant for IM/chat integration questions. Help the user analyze screenshots and implement chat features using appropriate SDKs."

# 从 cases.json 提取 case 信息 (依赖 jq)
if ! command -v jq &> /dev/null; then
  echo "错误: 需要安装 jq (brew install jq)"
  exit 1
fi

CASE_COUNT=$(jq '.cases | length' "$CASES_FILE")
echo "=== Agent 模式自动化评估 ==="
echo "Case 数: $CASE_COUNT | 输出目录: $OUTPUT_DIR"
echo ""

run_case() {
  local case_idx=$1
  local group=$2
  local run_num=$3

  local case_id=$(jq -r ".cases[$case_idx].id" "$CASES_FILE")
  local prompt=$(jq -r ".cases[$case_idx].prompt" "$CASES_FILE")
  local images=$(jq -r ".cases[$case_idx].images[]" "$CASES_FILE")

  # 构建图片引用 (在 prompt 前加上图片路径让 CLI 读取)
  local image_refs=""
  for img in $images; do
    local img_path="$PROJECT_ROOT/$img"
    image_refs="${image_refs}请分析这张截图: $img_path\n"
  done

  local full_prompt="${image_refs}${prompt}"
  local output_file="$OUTPUT_DIR/${case_id}-${group}-run${run_num}.md"

  # 选择 system prompt
  local sys_prompt
  if [ "$group" = "A" ]; then
    sys_prompt="$SYSTEM_A"
  else
    sys_prompt="$SYSTEM_B"
  fi

  echo "  [$case_id-$group] run $run_num 开始..."

  # 使用 claude CLI 非交互模式执行
  claude -p \
    --model claude-opus-4-7 \
    --system-prompt "$sys_prompt" \
    --allowedTools "Read" \
    --output-format text \
    "$full_prompt" \
    > "$output_file" 2>&1

  local exit_code=$?
  if [ $exit_code -eq 0 ]; then
    echo "  [$case_id-$group] run $run_num 完成 → $output_file"
  else
    echo "  [$case_id-$group] run $run_num 失败 (exit $exit_code)"
  fi
}

# 主循环
for ((i=0; i<CASE_COUNT; i++)); do
  case_id=$(jq -r ".cases[$i].id" "$CASES_FILE")

  # 过滤 case
  if [ -n "$TARGET_CASE" ] && [ "$case_id" != "CASE-$TARGET_CASE" ]; then
    continue
  fi

  for group in A B; do
    # 过滤 group
    if [ -n "$TARGET_GROUP" ] && [ "$group" != "$TARGET_GROUP" ]; then
      continue
    fi

    for ((r=1; r<=RUNS; r++)); do
      run_case $i "$group" $r
    done
  done
done

echo ""
echo "=== 评估完成 ==="
echo "结果目录: $OUTPUT_DIR"
echo ""
echo "下一步: 运行 AI 评分"
echo "  python scripts/score_agent_eval.py --input $OUTPUT_DIR"
