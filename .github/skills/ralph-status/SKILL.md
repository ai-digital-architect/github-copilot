---
name: ralph-status
description: >
  Shows the current status of the continuous agent loop: iteration count,
  tasks complete vs remaining, test results, and recent git history.
  Trigger when asked for "loop status", "ralph status", or "how far
  along".
---

## :clipboard: Loop Status Report

Gather and display:

1. **Plan progress**: Read `fix_plan.md` — count `[x]` vs
   `[ ]` tasks
2. **Loop state**: Read `.ralph/state.json` if exists —
   iteration count, bounds
3. **Test health**: Run test suite and report pass/fail counts
4. **Recent commits**: `git log --oneline -10`
5. **Backpressure events**: Check `.ralph/backpressure.log`
   if exists

Present as a structured summary.