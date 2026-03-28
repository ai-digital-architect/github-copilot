---
post_title: "Hook Architecture"
author1: "copilot-architecture"
post_slug: "hook-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["hooks", "safety", "copilot"]
ai_note: "AI-generated architecture documentation"
summary: >
  Hook event types, trigger conditions, backpressure
  flow, and safety boundary enforcement.
post_date: "2025-07-17"
---

## :shield: Overview

Hooks are safety-enforcement interceptors that fire
before or after tool invocations inside the Copilot
agent loop. They prevent destructive actions, validate
outputs, and apply backpressure when the agent writes
too aggressively.

All hooks are configured in `.vscode/settings.json`
under the `github.copilot.chat.codeGeneration.hooks`
key.

## :gear: Hook Event Types

Copilot exposes two event types that hooks can
intercept:

| Event | Fires | Use Case |
|-------|-------|----------|
| `PreToolUse` | Before a tool executes | Block dangerous commands |
| `PostToolUse` | After a tool returns | Validate output quality |

## :wrench: Hook Flow

```mermaid
flowchart TD
    A[Agent requests tool call] --> B{PreToolUse hooks}
    B -- all pass --> C[Tool executes]
    B -- any reject --> D[Tool call blocked]
    D --> E[Agent receives rejection reason]
    C --> F{PostToolUse hooks}
    F -- all pass --> G[Result returned to agent]
    F -- any reject --> H[Result discarded / retry]
    H --> A
    E --> A
```

### PreToolUse Gate

PreToolUse hooks inspect the tool name and arguments
before execution. If any hook returns a rejection, the
tool call is blocked and the agent receives an error
message explaining why.

### PostToolUse Validation

PostToolUse hooks inspect the tool's output. They are
used principally for JSON/XML schema validation to
ensure downstream consumers receive well-formed data.

## :clipboard: Hook Catalog

The workspace defines six hooks covering safety,
quality, and automation:

| # | Hook | Event | Trigger Condition | Action |
|---|------|-------|--------------------|--------|
| 1 | `loop-safety` | `PreToolUse` | Iteration count exceeds `MAX_ITERATIONS` (10) | Reject tool call, signal loop exit |
| 2 | `backpressure-on-write` | `PreToolUse` | More than 5 file writes in a single iteration | Reject write, force commit checkpoint |
| 3 | `auto-commit-on-green` | `PostToolUse` | Test runner returns exit code 0 | Stage and commit passing changes |
| 4 | `validate-extraction-json` | `PostToolUse` | Extraction tool produces output | Validate against extraction JSON schema |
| 5 | `validate-drawio-xml` | `PostToolUse` | Diagram generator produces output | Validate XML structure with `xml.etree.ElementTree` |
| 6 | `validate-enrichment-json` | `PostToolUse` | Enrichment tool produces output | Validate against enrichment JSON schema |

## :ocean: Backpressure Flow

Backpressure prevents the agent from accumulating
large, hard-to-review diffs. When the write-count
threshold is exceeded, the hook forces a commit
checkpoint before allowing further writes.

```mermaid
sequenceDiagram
    participant Agent
    participant Hook as backpressure-on-write
    participant FS as File System
    participant Git

    Agent->>Hook: PreToolUse(write, file_5)
    Hook->>Hook: write_count = 5 (threshold)
    Hook-->>Agent: REJECT — commit checkpoint required
    Agent->>Git: git add -A && git commit
    Git-->>Agent: Commit created
    Agent->>Hook: PreToolUse(write, file_5)
    Hook->>Hook: write_count reset to 0
    Hook-->>Agent: ALLOW
    Agent->>FS: Write file
    FS-->>Agent: OK
```

### Backpressure Thresholds

| Parameter | Value | Description |
|-----------|-------|-------------|
| Write threshold | 5 | Max file writes per iteration |
| Reset trigger | `git commit` | Clears the write counter |
| Scope | Single iteration | Counter resets on new iteration |

## :lock: Blocked Commands

The following commands are blocked by PreToolUse hooks
to enforce safety boundaries:

| Command | Reason |
|---------|--------|
| `terraform` CLI | Infrastructure changes require human review |
| `xmllint` | Use Python `xml.etree.ElementTree` instead |
| `rm -rf` | Destructive — requires explicit confirmation |
| `git push --force` | Rewrites shared history |
| `git reset --hard` | Discards uncommitted work |

## :file_folder: Configuration

Hooks are declared in `.vscode/settings.json`. Each
entry specifies the event type, a match pattern, and
the command to execute:

```json
{
  "github.copilot.chat.codeGeneration.hooks": {
    "preToolUse": [
      {
        "match": "*",
        "command": "loop-safety"
      },
      {
        "match": "write_file",
        "command": "backpressure-on-write"
      }
    ],
    "postToolUse": [
      {
        "match": "run_tests",
        "command": "auto-commit-on-green"
      },
      {
        "match": "extract_repo",
        "command": "validate-extraction-json"
      },
      {
        "match": "generate_diagram",
        "command": "validate-drawio-xml"
      },
      {
        "match": "enrich_pipeline",
        "command": "validate-enrichment-json"
      }
    ]
  }
}
```

## :test_tube: Testing Hooks

Each hook should be tested in isolation by simulating
tool calls and verifying the accept/reject decision:

1. **Unit tests** — Assert rejection on threshold breach
2. **Integration tests** — Verify end-to-end flow with
   a mock tool invocation
3. **Regression tests** — Ensure blocked commands remain
   blocked after configuration changes
