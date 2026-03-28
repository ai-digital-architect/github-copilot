#!/usr/bin/env bash
# PostToolUse hook — auto-commit when tests pass.
set -euo pipefail

input=$(cat)
tool_input=$(echo "$input" | jq -r '.tool_input.command // .command // ""')

# Only trigger on test commands
if ! echo "$tool_input" | grep -qE '(pnpm test|pytest|cargo test|go test|vitest|npm test)'; then
  exit 0
fi

# Check if command succeeded
exit_code=$(echo "$input" | jq -r '.tool_result.exit_code // .exit_code // 0')
if [[ "$exit_code" -ne 0 ]]; then
  exit 0
fi

# Auto-commit if there are changes
if [[ -n "$(git status --porcelain 2>/dev/null)" ]]; then
  git add -A
  iteration="unknown"
  if [[ -f ".ralph/state.json" ]]; then
    iteration=$(jq -r '.iteration // 0' .ralph/state.json 2>/dev/null || echo "0")
  fi
  git commit -m "ralph: iteration $iteration — tests passing" --no-verify 2>/dev/null || true
fi

exit 0