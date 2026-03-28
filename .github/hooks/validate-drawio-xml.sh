#!/usr/bin/env bash
# postToolUse: validates draw.io XML well-formedness after file writes
set -euo pipefail

input=$(cat)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // .file_path // ""')

# Only validate draw.io XML files
if [[ ! "$file_path" =~ \.drawio\.xml$ ]]; then
  exit 0
fi

# Validate XML well-formedness using Python (NOT xmllint)
if ! python3 -c "import xml.etree.ElementTree as ET; ET.parse('$file_path')" 2>/dev/null; then
  echo "ERROR: Malformed XML in $file_path" >&2
  exit 1
fi

# Verify it contains mxGraphModel (basic draw.io structure check)
if ! grep -q 'mxGraphModel' "$file_path" 2>/dev/null; then
  echo "ERROR: $file_path does not contain mxGraphModel element" >&2
  exit 1
fi

exit 0
