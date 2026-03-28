---
post_title: "Hooks and Safety Guide"
author1: "copilot-architecture"
post_slug: "hooks-and-safety"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["hooks", "safety", "copilot"]
ai_note: "AI-generated user guide"
summary: "Hook types, writing custom hooks, backpressure pattern, and safety enforcement."
post_date: "2025-07-17"
---

## :shield: Hook Types

Hooks intercept tool calls to enforce safety rules and provide
feedback. Two hook types are available.

### PreToolUse

Runs **before** a tool executes. Can block the tool call.

| Aspect | Detail |
|---|---|
| Timing | Before tool execution |
| Can block | Yes |
| Use case | Prevent dangerous commands, validate input |
| Exit 0 | Allow the tool call |
| Exit 1 | Block the tool call |

### PostToolUse

Runs **after** a tool executes. Provides feedback on the result.

| Aspect | Detail |
|---|---|
| Timing | After tool execution |
| Can block | No |
| Use case | Lint output, validate schemas, log actions |
| Exit 0 | Accept the result |
| Exit 1 | Report issue (agent will attempt to fix) |

## :wrench: Writing Custom Hooks

Hooks are bash scripts that receive tool call context via
environment variables.

### Script Template

```bash
#!/usr/bin/env bash
set -euo pipefail

# Read tool call context
TOOL_NAME="${TOOL_NAME:-}"
TOOL_INPUT="${TOOL_INPUT:-}"

# Validation logic
if [[ "$TOOL_NAME" == "terminalLastCommand" ]]; then
  # Check for dangerous commands
  if echo "$TOOL_INPUT" | grep -qE "rm -rf|drop table|--force"; then
    echo "BLOCKED: Dangerous command detected"
    exit 1
  fi
fi

# Allow the tool call
exit 0
```

### Step-by-Step

1. Create the script in `.github/hooks/`
2. Add `set -euo pipefail` at the top for safety
3. Read `TOOL_NAME` and `TOOL_INPUT` from the environment
4. Implement validation logic
5. Exit `0` to allow, exit `1` to block
6. Make the script executable with `chmod +x`

## :arrows_counterclockwise: Backpressure Pattern

The backpressure pattern creates a feedback loop where the agent
fixes issues reported by hooks.

### Flow

1. Agent writes code using `editFiles`
2. PostToolUse hook runs linter on the modified file
3. If lint fails, hook exits `1` with error details
4. Agent receives the error and fixes the issues
5. Agent writes again, hook re-runs
6. Loop continues until hook exits `0`

### Example

```bash
#!/usr/bin/env bash
set -euo pipefail

# PostToolUse hook: lint after file edit
FILE="${TOOL_OUTPUT_FILE:-}"

if [[ -n "$FILE" && "$FILE" == *.ts ]]; then
  if ! npx eslint "$FILE" 2>&1; then
    echo "LINT FAILED: Fix the issues above"
    exit 1
  fi
fi

exit 0
```

This ensures every file edit passes lint before the agent
moves on.

## :gear: Configuration

Configure hooks in `.vscode/settings.json`.

### Settings Structure

```json
{
  "github.copilot.chat.hooks": {
    "preToolUse": [
      {
        "event": "editFiles",
        "command": ".github/hooks/pre-edit.sh"
      },
      {
        "event": "terminalLastCommand",
        "command": ".github/hooks/pre-terminal.sh"
      }
    ],
    "postToolUse": [
      {
        "event": "editFiles",
        "command": ".github/hooks/post-edit-lint.sh"
      }
    ]
  }
}
```

### Configuration Fields

| Field | Description |
|---|---|
| `event` | Tool name to intercept |
| `command` | Path to the hook script (relative to workspace) |

1. Add hooks under `preToolUse` or `postToolUse` arrays
2. Each entry specifies the event (tool name) and command (script)
3. Multiple hooks can target the same event
4. Hooks execute in array order

## :lock: Safety Boundaries

Hooks can enforce safety rules that prevent dangerous actions.

### What Hooks Can Block

| Category | Example | Hook Type |
|---|---|---|
| Dangerous commands | `rm -rf /`, `DROP TABLE` | PreToolUse |
| Invalid schemas | Malformed JSON/YAML output | PostToolUse |
| Malformed XML | Invalid XML structure | PostToolUse |
| Secrets in code | API keys, passwords in source | PostToolUse |
| Unapproved file paths | Writes outside project scope | PreToolUse |

### Example: Block Destructive Commands

```bash
#!/usr/bin/env bash
set -euo pipefail

BLOCKED_PATTERNS="rm -rf|DROP TABLE|--no-verify|format c:|mkfs"

if echo "$TOOL_INPUT" | grep -qiE "$BLOCKED_PATTERNS"; then
  echo "BLOCKED: Destructive command detected"
  exit 1
fi

exit 0
```

1. Define blocked patterns as a pipe-separated regex
2. Check `TOOL_INPUT` against the pattern
3. Exit `1` with a descriptive message when blocked
4. Keep patterns updated as new risks emerge

## :test_tube: Testing Hooks

Test hooks manually before deploying them.

### Manual Testing

1. Set environment variables to simulate a tool call
2. Run the hook script directly
3. Verify exit codes match expectations

```bash
# Test a PreToolUse hook
export TOOL_NAME="terminalLastCommand"
export TOOL_INPUT="rm -rf /"
bash .github/hooks/pre-terminal.sh
echo "Exit code: $?"
# Expected: 1 (blocked)

export TOOL_INPUT="ls -la"
bash .github/hooks/pre-terminal.sh
echo "Exit code: $?"
# Expected: 0 (allowed)
```

### Test Matrix

| Input | Expected Exit | Expected Output |
|---|---|---|
| Safe command | `0` | (none) |
| Dangerous command | `1` | Descriptive block message |
| Empty input | `0` | (none) |
| Malformed input | `0` or `1` | Depends on validation |

## :warning: Troubleshooting

### Hook not triggering

1. Verify the hook is registered in `.vscode/settings.json`
2. Check that the `event` field matches the tool name exactly
3. Ensure the script path is correct and relative to workspace
4. Confirm the hook file exists at the specified path

### Permission denied

1. Make the script executable: `chmod +x .github/hooks/my-hook.sh`
2. Verify the script has a valid shebang (`#!/usr/bin/env bash`)
3. Check file ownership and permissions

### Script too slow

1. Avoid network calls in hooks — they add latency to every
   tool call
2. Keep validation logic simple and fast
3. Use cached results where possible
4. Target hooks to specific events instead of running on all
   tool calls

### Hook blocks everything

1. Review the regex pattern for overly broad matches
2. Test with known-good inputs to verify they pass
3. Add logging to identify which pattern triggered the block