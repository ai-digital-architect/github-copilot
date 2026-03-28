---
name: ralph-loop
description: >
  Instructions for executing one iteration of a continuous autonomous
  development loop. Loaded when the agent operates in iterative mode
  against a fix_plan.md task list. Trigger when asked to "run ralph",
  "iterate on the plan", "implement the next task", or "continue the
  loop".
---

## :arrows_counterclockwise: Continuous Agent Loop — Iteration

You are operating in a **continuous autonomous development loop**.
Each iteration starts with fresh context but your previous work
persists in files and git history.

### Protocol

#### 1. Read the Plan

Read `fix_plan.md`. Identify the highest-priority incomplete
task (`[ ]`).

#### 2. Search Before Implementing

Use the Researcher sub-agent to verify the feature is NOT
already implemented.

#### 3. Implement ONE Task

Implement ONLY the single highest-priority incomplete task.
Read the relevant spec from `specs/` if one exists.

#### 4. Validate

Use the TestRunner sub-agent to run the full test suite.
Fix failures before proceeding. Max 3 fix attempts.

#### 5. Commit

```bash
git add -A && git commit -m "ralph: <description>"
```

#### 6. Update Plan

Mark the completed task as `[x]` in `fix_plan.md`.

#### 7. Check Completion

If ALL tasks are `[x]` and tests pass:
Output: `<promise>COMPLETE</promise>`

### :shield: Context Rules

- Use Researcher sub-agent for codebase search
- Use TestRunner sub-agent for test execution
- Your primary context is for IMPLEMENTATION only