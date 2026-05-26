# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repo Is

Quality evaluation (UAT) for the `nexconn-chat` skill — an AI coding assistant skill that guides Nexconn Chat SDK integration. The repo contains:

- The skill itself (`.agents/skills/nexconn-chat/`)
- An automated AB testing pipeline (`eval/`) that compares model output **with skill** (Group A) vs **without skill** (Group B)
- Agent-mode evaluation cases (`eval/cases-agent/`) for screenshot + code-generation tasks run via Claude Code plugin

## Evaluation Pipeline

```
cases.json → run_eval.py → run_XXXX.json → score_eval.py → run_XXXX.scored.json → report.py → report.md
```

## Commands

All eval scripts run from the `eval/` directory using the venv at `eval/.venv`:

```bash
# Setup
cd eval
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Full evaluation run (16 text cases × 2 groups × N runs)
python scripts/run_eval.py

# Subset / single group
python scripts/run_eval.py --cases CASE-01 CASE-02 --group A --runs 1

# Score results
python scripts/score_eval.py --input results/run_XXXXXX.json

# Generate comparison report
python scripts/report.py --input results/run_XXXXXX.scored.json
```

Environment variables (set in shell profile or export before running):
- `ANTHROPIC_BASE_URL` — MaaS platform endpoint
- `ANTHROPIC_AUTH_TOKEN` — API auth token

## Architecture

- **Skill source**: `.agents/skills/nexconn-chat/SKILL.md` + `references/` — the content injected into Group A's prompt. Locked via `skills-lock.json` from a GitLab repo.
- **Text cases**: `eval/cases/cases.json` — 16 structured cases (channel selection, SDK choice, edge cases). Each has `prompt`, `expected_behavior`, `scoring_dimensions`, `tags`.
- **Agent cases**: `eval/cases-agent/` — 4 screenshot-based cases. Results are markdown files (`CASE-{1-4}-{A,B}.md`) produced by running Claude Code plugin manually against images in `static/image/`.
- **Scoring**: AI scorer uses 3 dimensions for consultation cases (`skill_trigger`, `sdk_reasonableness`, `product_completeness`) and up to 7 for integration cases.
- **Config**: `eval/config.json` — model (`claude-opus-4-7`), scorer model, runs_per_case, group definitions, scoring dimensions.

## Key Constraints

- The MaaS platform at `maas.rongcloud.net` does NOT support the `system` parameter — skill content must be injected into the user message body.
- `claude-opus-4-7` is the only available model on this platform (besides gpt-5.5).
- The model has strong agent behavior and may return `ToolUseBlock` instead of text. The eval runner includes retry logic with assistant prefill to force text responses.
- Agent cases (screenshot + implementation) cannot run through the API pipeline — they require Claude Code plugin execution.
