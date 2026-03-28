#!/usr/bin/env bash
# postToolUse: validates extraction JSON schema after file writes
set -euo pipefail

input=$(cat)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // .file_path // ""')

# Only validate extraction JSON files
if [[ ! "$file_path" =~ ^extractions/.*\.json$ ]]; then
  exit 0
fi

# Check JSON syntax
if ! jq empty "$file_path" 2>/dev/null; then
  echo "ERROR: Invalid JSON in $file_path" >&2
  exit 1
fi

# Check required fields
required_fields='.repo_name, .providers, .resources, .networking, .cross_repo_references'
if ! jq -e "$required_fields" "$file_path" >/dev/null 2>&1; then
  echo "ERROR: Missing required fields in $file_path" >&2
  echo "Required: repo_name, providers, resources, networking, cross_repo_references" >&2
  exit 1
fi

exit 0
