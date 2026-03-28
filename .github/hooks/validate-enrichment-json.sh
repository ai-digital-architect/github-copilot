#!/usr/bin/env bash
# postToolUse: validates enrichment JSON schema after file writes
set -euo pipefail

input=$(cat)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // .file_path // ""')

# Only validate enrichment JSON files
if [[ ! "$file_path" =~ ^enrichments/.*\.json$ ]]; then
  exit 0
fi

# Check JSON syntax
if ! jq empty "$file_path" 2>/dev/null; then
  echo "ERROR: Invalid JSON in $file_path" >&2
  exit 1
fi

# Check for enrichment-specific required sections
if echo "$file_path" | grep -q '\.enrichment\.json$'; then
  required='.repo_name, .ci_cd, .runtime_connections, .monitoring, .documentation'
  if ! jq -e "$required" "$file_path" >/dev/null 2>&1; then
    echo "ERROR: Missing required enrichment sections in $file_path" >&2
    echo "Required: repo_name, ci_cd, runtime_connections, monitoring, documentation" >&2
    exit 1
  fi
fi

exit 0
