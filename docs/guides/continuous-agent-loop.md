---
post_title: "Continuous Agent Loop Guide"
author1: "copilot-architecture"
post_slug: "continuous-agent-loop"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["loop", "copilot", "automation"]
ai_note: "AI-generated user guide"
summary: "How to use /ralph-init, /ralph-loop, Strategy A (SDK), Strategy B (Handoffs), and monitoring."
post_date: "2025-07-17"
---

## :rocket: Quick Start

1. Open the Copilot chat panel in VS Code.
2. Run `/ralph-init` to scaffold the loop infrastructure:
   - Creates `fix_plan.md` with task phases
   - Sets up the `state/` tracking directory
   - Makes an initial git commit
3. Run `/ralph-loop` to execute one iteration against the
   current plan.

## :arrows_counterclockwise: Strategy A: SDK

Strategy A runs the loop autonomously via the Python SDK
controller.

1. **Start the controller**

   ```bash
   python tools/ralph-loop-controller.py
   ```

2. The controller reads `fix_plan.md`, picks the next pending
   phase, implements it, runs tests, and updates the plan.
3. Each iteration commits on success and retries on failure.
4. **GitHub Actions trigger** — add a workflow dispatch to run
   the controller in CI:

   ```yaml
   on:
     workflow_dispatch:
       inputs:
         max_iterations:
           description: "Maximum loop iterations"
           default: "10"
   ```

5. The loop continues until all phases are marked `done` or
   the iteration limit is reached.

## :handshake: Strategy B: Handoffs

Strategy B gives you control over each transition between
specialized agents.

1. Start with `@ralph-planner` to decompose the task into
   phases and populate `fix_plan.md`.
2. Hand off to `@ralph-iterator` to implement the next
   pending phase.
3. After implementation, hand off to `@ralph-reviewer` for
   quality checks and test validation.
4. Repeat steps 2–3 until all phases are complete.
5. You approve each transition, maintaining human oversight
   at every step.

## :bar_chart: Monitoring

- Run `/ralph-status` to see current progress:
  - Iteration count
  - Tasks complete vs remaining
  - Recent test results
  - Git commit history
- Read `fix_plan.md` directly to inspect phase states
  (`pending`, `in-progress`, `done`, `failed`).

## :stop_sign: Completion

The loop signals completion by emitting:

```text
<promise>COMPLETE</promise>
```

This appears when all phases in `fix_plan.md` are `done` and
all tests pass. The controller exits cleanly after this signal.

## :warning: Troubleshooting

### Common Issues

| Symptom | Cause | Fix |
|---|---|---|
| Loop stuck on one phase | Test failure not resolved | Check test output, fix the failing test, then re-run `/ralph-loop` |
| Failed iterations accumulate | Persistent build error | Run `pnpm build` manually, resolve errors, then resume |
| State corruption in `fix_plan.md` | Concurrent edits or malformed YAML | Reset to last good commit with `git checkout -- fix_plan.md` and re-run `/ralph-init` |
| Controller exits immediately | No pending phases found | Verify `fix_plan.md` has phases with status `pending` |
| Git conflicts during commit | Uncommitted changes from outside the loop | Stash or commit external changes before running the controller |
