#!/usr/bin/env bash
# PreToolUse safety hook — block dangerous operations.
set -euo pipefail

input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command // .command // ""')

# Block dangerous patterns
if echo "$command" | grep -qE 'rm\s+-rf\s+/|sudo\s+rm|git push.*--force|chmod\s+777|>\s*/etc'; then
  echo '{"decision": "block", "reason": "Dangerous command blocked by loop safety hook"}' >&2
  exit 2
fi

# Block deletion of loop state files
if echo "$command" | grep -qE 'rm.*\.ralph/|rm.*fix_plan|rm.*PROMPT\.md|rm.*specs/'; then
  echo '{"decision": "block", "reason": "Cannot delete loop state files"}' >&2
  exit 2
fi

exit 0