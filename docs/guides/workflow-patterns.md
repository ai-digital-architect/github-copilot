---
post_title: "Workflow Patterns Guide"
author1: "copilot-architecture"
post_slug: "workflow-patterns"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["patterns", "workflows", "copilot"]
ai_note: "AI-generated user guide"
summary: "Pattern selection guide with walkthroughs for all 13 patterns."
post_date: "2025-07-17"
---

## :dart: Pattern Selection

Use the table below to choose the right pattern for your task.

| Pattern | When to Use | Prompt Command |
|---|---|---|
| Sequential Pipeline | Multi-stage feature builds | `@pipeline-orchestrator` |
| Fan-out/Fan-in | Parallel independent work units | `@fan-out-coordinator` |
| Self-Reflection | Quality-gated code iteration | `@quality-coder` |
| Map-Reduce | Batch analysis across modules | `/analyze-all-modules` |
| Human-in-the-Loop | Risky or destructive changes | `/safe-execute` |
| Explore-then-Implement | Unfamiliar codebases | `/explore-and-build` |
| Incremental Migration | Module-by-module migration | `@migration-coordinator` |
| Contract Testing | API compatibility checks | `@contract-tester` |
| Template Instantiation | Scaffold new features | `/scaffold-feature` |
| Postmortem | Incident analysis | `@postmortem-assistant` |
| PR Review | Code review orchestration | `@pr-review-orchestrator` |
| Build Triage | CI failure diagnosis | `@build-triager` |
| Environment Parity | Config drift detection | `@env-parity-checker` |

## :link: Sequential Pipeline

Use `@pipeline-orchestrator` for multi-stage feature builds where
each stage depends on the output of the previous one.

1. Define stages in order (e.g., scaffold, implement, test, lint)
2. Each stage produces typed output consumed by the next
3. A validation gate runs between stages
4. If a gate fails, the pipeline halts and reports the failure

```text
@pipeline-orchestrator Build the authentication module
```

## :zap: Fan-out/Fan-in

Use `@fan-out-coordinator` when you have parallel independent
work units that can execute concurrently.

1. Coordinator splits the task into independent sub-tasks
2. Sub-agents execute each sub-task in isolation
3. Results are collected and merged by the coordinator
4. Conflicts are resolved using the merge strategy

```text
@fan-out-coordinator Refactor all service modules to use new error handling
```

## :arrows_counterclockwise: Self-Reflection

Use `@quality-coder` for quality-gated code where the output
is reviewed by a critic before acceptance.

1. Generator produces initial code
2. Critic scores the output on five dimensions
3. If below threshold, generator revises based on feedback
4. Loop continues until the quality gate passes or max iterations

```text
@quality-coder Implement the rate limiter with production-grade quality
```

## :bar_chart: Map-Reduce

Use `/analyze-all-modules` for batch analysis across many files
or modules.

1. Map phase: each module is analyzed independently
2. Reduce phase: results are aggregated into a summary
3. Output includes per-module findings and overall statistics

```text
/analyze-all-modules Check for deprecated API usage
```

## :handshake: Human-in-the-Loop

Use `/safe-execute` for risky changes that require human
approval before execution.

1. Agent proposes the change with a detailed diff
2. Human reviews and approves or rejects
3. Only approved changes are applied
4. Rejected changes are logged with the reason

```text
/safe-execute Drop the legacy users table
```

## :mag: Explore-then-Implement

Use `/explore-and-build` when working with unfamiliar code
where understanding must precede implementation.

1. Exploration phase: agent reads code, maps dependencies
2. Summary phase: agent presents findings for confirmation
3. Implementation phase: agent builds with full context
4. Verification phase: tests confirm correctness

```text
/explore-and-build Add caching to the payment service
```

## :arrows_counterclockwise: Incremental Migration

Use `@migration-coordinator` for module-by-module migrations
that preserve backward compatibility.

1. Dependency graph determines migration order
2. Each module is migrated with a compatibility shim
3. Tests run after each module migration
4. Rollback procedure is documented per module

```text
@migration-coordinator Migrate from REST to gRPC
```

## :test_tube: Contract Testing

Use `@contract-tester` to verify API compatibility between
producers and consumers.

1. Extract contracts from API definitions
2. Generate test cases for each contract
3. Run tests against both producer and consumer
4. Report compatibility matrix

```text
@contract-tester Verify v2 API backward compatibility
```

## :hammer_and_wrench: Template Instantiation

Use `/scaffold-feature` to generate boilerplate from
predefined templates.

1. Select the template matching your feature type
2. Provide required parameters (name, module, etc.)
3. Agent generates files from the template
4. Post-generation validation ensures correctness

```text
/scaffold-feature Create a new CRUD service for orders
```

## :warning: Postmortem

Use `@postmortem-assistant` for structured incident analysis
following the postmortem template.

1. Collect incident timeline and logs
2. Run 5 Whys root cause analysis
3. Identify contributing factors
4. Generate prioritized action items

```text
@postmortem-assistant Analyze the 2025-07-15 outage
```

## :clipboard: PR Review

Use `@pr-review-orchestrator` for comprehensive code review
across multiple dimensions.

1. Security review pass
2. Performance review pass
3. Style and convention review pass
4. Summary with prioritized findings

```text
@pr-review-orchestrator Review PR #42
```

## :wrench: Build Triage

Use `@build-triager` for diagnosing CI build failures
systematically.

1. Parse build logs for error patterns
2. Classify failure type (compile, test, lint, infra)
3. Suggest targeted fix based on pattern database
4. Optionally apply fix and re-run

```text
@build-triager Diagnose the failing main branch build
```

## :shield: Environment Parity

Use `@env-parity-checker` to detect configuration drift
across environments.

1. Load baseline environment configuration
2. Compare dev, staging, and production configs
3. Flag divergences outside allowed thresholds
4. Generate parity report with remediation steps

```text
@env-parity-checker Compare staging and production configs
```

## Troubleshooting

### Pattern not triggering

1. Verify the agent or prompt file exists in `.github/`
2. Check that the name matches (case-sensitive)
3. Ensure the tools whitelist includes required tools

### Unexpected results

1. Review the pattern's expected input format
2. Check that upstream stage output matches downstream input
3. Inspect intermediate results in the pipeline log

### Performance issues

1. Reduce fan-out parallelism for large workloads
2. Increase timeout for long-running analysis stages
3. Use incremental mode instead of full re-analysis