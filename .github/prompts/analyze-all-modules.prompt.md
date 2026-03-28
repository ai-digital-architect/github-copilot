---
mode: agent
description: >
  Run map-reduce analysis across all modules in the project.
---

Analyze all modules in this project using map-reduce.

Use @map-reduce-coordinator to:

1. Enumerate all top-level modules
2. Fan out **Item Worker** for each module to analyze:
   - Dependencies (internal and external)
   - Code complexity
   - Test coverage status
   - Potential issues
3. Invoke **Result Reducer** to aggregate findings
4. Present summary table with per-module scores

${input}