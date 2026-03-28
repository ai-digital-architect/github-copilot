---
mode: agent
description: >
  Execute one iteration of the continuous development loop. Reads
  fix_plan.md, implements the next task, validates, and commits.
---

You are executing one iteration of a continuous agent loop.

Read `fix_plan.md` and implement the highest-priority incomplete task.
Follow the protocol defined in the ralph-loop skill.
Use @RalphIterator agent for the implementation if available.

Task context: ${input}