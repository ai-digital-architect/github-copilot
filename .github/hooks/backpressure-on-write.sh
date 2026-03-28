#!/usr/bin/env bash
# PostToolUse hook — lint and typecheck after file writes.
set -euo pipefail

input=$(cat)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // .file_path // ""')

if [[ -z "$file_path" ]]; then
  exit 0
fi

errors=""

case "$file_path" in
  *.ts|*.tsx)
    lint_result=$(npx eslint "$file_path" --fix --quiet 2>&1) || errors+="$lint_result\n"
    type_result=$(npx tsc --noEmit 2>&1) || errors+="$type_result\n"
    ;;
  *.py)
    lint_result=$(ruff check "$file_path" --fix 2>&1) || errors+="$lint_result\n"
    type_result=$(mypy "$file_path" 2>&1) || errors+="$type_result\n"
    ;;
esac

if [[ -n "$errors" ]]; then
  mkdir -p .ralph
  echo "{\"file\": \"$file_path\", \"errors\": $(echo -e "$errors" | head -20 | jq -Rs .)}" >> .ralph/backpressure.log
fi

exit 0