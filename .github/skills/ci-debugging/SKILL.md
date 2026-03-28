---
name: ci-debugging
description: >
  Framework for diagnosing CI build failures. Covers log parsing,
  commit bisection, common error patterns, and fix strategies.
  Use when triaging build or test failures.
---

## :mag: Triage Steps

1. Parse failure log for error messages
2. Classify error type (compile, test, lint, deploy)
3. Identify failing file and line number
4. Read last 10 commits to failing files
5. Propose fix with confidence level

## :warning: Common Patterns

See [common-errors.md](./references/common-errors.md) for known error patterns
and their standard fixes.

## :level_slider: Confidence Levels

- **High**: Single root cause, clear fix
- **Medium**: Likely cause, fix may need iteration
- **Low**: Multiple possible causes, needs investigation