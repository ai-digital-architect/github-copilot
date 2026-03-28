---
post_title: "Continuous Loop Architecture"
author1: "copilot-architecture"
post_slug: "continuous-loop-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["loop", "copilot", "automation"]
ai_note: "AI-generated architecture documentation"
summary: >
  Strategy A vs B comparison, state management,
  completion detection, and safety.
post_date: "2025-07-17"
---

## :arrows_counterclockwise: Overview

The continuous loop architecture defines how Copilot
agents iterate autonomously over a task list until all
work is complete. Two strategies are supported, each
with different autonomy levels and human involvement.

## :robot: Strategy A — SDK Autonomous

Strategy A uses the Copilot SDK to run agents in a
fully autonomous loop. The agent reads a plan file,
implements the next task, runs tests, and advances
without human intervention.

```mermaid
flowchart TD
    A[SDK triggers agent] --> B[Read fix_plan.md]
    B --> C{Pending tasks?}
    C -- yes --> D[Implement next task]
    D --> E[Run tests]
    E --> F{Tests pass?}
    F -- yes --> G[Commit changes]
    G --> H[Update fix_plan.md]
    H --> I{Safety bounds OK?}
    I -- yes --> B
    I -- no --> J[Exit — bounds exceeded]
    F -- no --> K[Fix failure]
    K --> E
    C -- no --> L["Output <promise>COMPLETE</promise>"]
```

### Strategy A Characteristics

| Aspect | Detail |
|--------|--------|
| Trigger | SDK / GitHub Actions |
| Human involvement | None during execution |
| Completion signal | `<promise>COMPLETE</promise>` |
| Best for | Deterministic, well-scoped tasks |
| Risk level | Higher — requires strong safety hooks |

## :handshake: Strategy B — Handoffs Human-Supervised

Strategy B uses agent handoffs with a human in the
loop. The agent completes one phase, then hands off to
the user for review before the next phase begins.

```mermaid
flowchart TD
    A[User starts agent] --> B[Read fix_plan.md]
    B --> C{Pending tasks?}
    C -- yes --> D[Implement next task]
    D --> E[Run tests]
    E --> F{Tests pass?}
    F -- yes --> G[Commit changes]
    G --> H[Update fix_plan.md]
    H --> I[Hand off to user for review]
    I --> J{User approves?}
    J -- yes --> B
    J -- no --> K[User provides feedback]
    K --> D
    F -- no --> L[Fix failure]
    L --> E
    C -- no --> M["Output <promise>COMPLETE</promise>"]
```

### Strategy B Characteristics

| Aspect | Detail |
|--------|--------|
| Trigger | User invocation in VS Code |
| Human involvement | Review after each phase |
| Completion signal | `<promise>COMPLETE</promise>` |
| Best for | Complex, ambiguous, or high-risk tasks |
| Risk level | Lower — human gate on each iteration |

## :bar_chart: Strategy Comparison

| Dimension | Strategy A (SDK) | Strategy B (Handoffs) |
|-----------|-----------------|----------------------|
| Autonomy | Fully autonomous | Human-supervised |
| Speed | Faster — no wait | Slower — review gate |
| Safety | Hook-dependent | Human + hook safety |
| Scope | Narrow, well-defined | Broad, exploratory |
| Rollback | Automated checkpoints | Manual review points |
| Use case | CI pipelines, batch | Interactive development |

## :file_folder: State Management via fix_plan.md

The `fix_plan.md` file is the single source of truth
for loop state. Each task is tracked with a status
field that the agent updates after each iteration.

### Task States

| Status | Meaning |
|--------|---------|
| `pending` | Not yet started |
| `in-progress` | Currently being worked on |
| `done` | Completed and tests passing |
| `blocked` | Cannot proceed — needs input |

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> in_progress : Agent picks task
    in_progress --> done : Tests pass + committed
    in_progress --> blocked : External dependency
    blocked --> in_progress : Dependency resolved
    done --> [*]
```

### Plan File Structure

```markdown
## Phase 1 — Extract data
- Status: done
- Commit: abc1234

## Phase 2 — Validate output
- Status: in-progress

## Phase 3 — Generate diagram
- Status: pending
```

## :checkered_flag: Completion Detection

The loop terminates when all tasks in `fix_plan.md`
show status `done` and all tests pass. The agent then
outputs the completion signal:

```
<promise>COMPLETE</promise>
```

### Completion Checklist

1. All phases in `fix_plan.md` are `done`
2. All tests pass (`pytest` / `vitest`)
3. No uncommitted changes remain
4. No blocked tasks exist

## :shield: Safety Bounds

Safety bounds prevent runaway loops and excessive
resource consumption. These limits are enforced by
hooks and the loop controller.

| Parameter | Limit | Enforcement |
|-----------|-------|-------------|
| Max iterations | 10 | `loop-safety` hook rejects tool calls |
| Max time | 30 min | Loop controller timeout |
| Stuck threshold | 3 | Consecutive iterations with no progress trigger exit |
| Failed test limit | 5 | Consecutive test failures trigger exit |

### Bound Violation Behavior

When a safety bound is exceeded:

1. The current iteration is halted
2. All pending changes are committed as a checkpoint
3. The agent outputs a diagnostic summary
4. The loop exits with a non-zero status code

```mermaid
flowchart LR
    A[Bound exceeded] --> B[Halt iteration]
    B --> C[Commit checkpoint]
    C --> D[Output diagnostics]
    D --> E[Exit loop]
```

## :lock: Anti-Patterns

Avoid these patterns when operating in continuous loop
mode:

- **Skipping tests** — Every iteration must run tests
  before committing
- **Large diffs** — Commit after each task, not at the
  end of the loop
- **Ignoring blocked tasks** — Address or escalate
  blocked tasks immediately
- **Disabling hooks** — Safety hooks must remain active
  throughout the loop
