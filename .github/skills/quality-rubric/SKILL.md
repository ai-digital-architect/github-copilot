---
name: quality-rubric
description: >
  Scoring rubric for the self-reflection loop critic. Defines five
  dimensions, scoring scale, and pass/fail threshold.
  Use when implementing quality review loops.
---

## :bar_chart: Dimensions (score 1-5 each)

| Dimension | 1 (Poor) | 3 (Adequate) | 5 (Excellent) |
|-----------|----------|--------------|---------------|
| Correctness | Broken logic | Works for happy path | Handles all edge cases |
| Security | Known vulnerabilities | No obvious issues | Defense in depth |
| Performance | O(n²) or worse | Acceptable | Optimal |
| Maintainability | Spaghetti code | Readable | Self-documenting |
| Test Coverage | No tests | Happy path tested | Full coverage |

## :white_check_mark: Pass Threshold

- Overall score = average of 5 dimensions
- Pass: overall >= 4.0
- Fail: overall < 4.0
- Max iterations: 3