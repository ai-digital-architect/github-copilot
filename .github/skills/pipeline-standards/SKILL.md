---
name: pipeline-standards
description: >
  Defines the sequential pipeline stage contract: each stage must
  produce typed output, run validation, and gate the next stage.
  Use when orchestrating multi-stage sequential workflows.
---

## :link: Stage Contract

Each pipeline stage MUST:

1. Accept typed input from the previous stage
2. Produce typed output for the next stage
3. Run validation before passing to next stage
4. Return status: `pass` | `fail` | `skip`

## :stop_sign: Gating Rules

- A stage may only advance if the previous stage returned `pass`
- After 2 consecutive failures, halt the pipeline
- Report partial results up to the failure point

## :arrows_counterclockwise: Rollback

If a stage fails after modifying files, revert changes before retrying.