---
post_title: "Workflow Patterns Architecture"
author1: "copilot-architecture"
post_slug: "workflow-patterns-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["patterns", "workflows", "copilot"]
ai_note: "AI-generated architecture documentation"
summary: "Pattern catalog with architecture mapping, reusable components, and composition guidelines."
post_date: "2025-07-17"
---

## :dart: Overview

This document maps all 13 workflow patterns to their GitHub Copilot
customization architecture, identifies reusable agent components
shared across patterns, and provides composition guidelines for
selecting the right pattern based on task characteristics.

## :books: Pattern Catalog

| # | Pattern | Agent Count | Agent Type | Key Agents | Prompt Command |
|---|---|---|---|---|---|
| 1 | Sequential Pipeline | 6 | Parent + Sub-agents + Handoffs | Pipeline Orchestrator, Schema Designer, Entity Builder, API Builder, UI Builder, Test Writer | Direct agent invocation |
| 2 | Parallel Fan-out / Fan-in | 3 | Parent + Sub-agents | Fan-out Coordinator, Module Worker, Merge Agent | Direct agent invocation |
| 3 | Self-Reflection Loop | 2 | Parent + Sub-agent | Quality Coder, Critic | Direct agent invocation |
| 4 | Human-in-the-Loop | 2 | Handoff pair | Proposer, Executor | `/safe-execute` |
| 5 | Explore-then-Implement | 3 | Parent + Sub-agents | Feature Builder, Researcher, Implementer | `/explore-and-build` |
| 6 | Incremental Migration | 2 | Parent + Sub-agent | Migration Coordinator, Module Migrator | Direct agent invocation |
| 7 | Contract Testing | 3 | Parent + Sub-agents | Contract Tester, Contract Extractor, Contract Verifier | Direct agent invocation |
| 8 | Template Instantiation | 1 | Standalone (prompt-driven) | Scaffolder (via prompt) | `/scaffold-feature` |
| 9 | Postmortem Assistant | 1 | Standalone | Postmortem Assistant | Direct agent invocation |
| 10 | PR Review Pipeline | 6 | Parent + Sub-agents | PR Review Orchestrator, Diff Analyzer, Security Reviewer, Style Checker, Coverage Checker, Review Summarizer | SDK-triggered |
| 11 | Build Failure Triage | 1 | Standalone | Build Triager | SDK / GitHub Actions |
| 12 | Environment Parity Check | 1 | Standalone | Environment Parity Checker | Direct agent invocation |
| 13 | Map-Reduce | 3 | Parent + Sub-agents | Map-Reduce Coordinator, Item Worker, Result Reducer | `/analyze-all-modules` |

## :recycle: Reusable Agent Components

Several agent archetypes appear across multiple patterns. Recognizing
these shared components reduces duplication and enforces consistency.

### Read-Only Researcher

- **Used in**: Explore-then-Implement, Contract Testing, PR Review Pipeline
- **Tools**: `['codebase', 'search', 'fetch', 'usages']`
- **Role**: Gathers context and produces structured summaries without
  modifying any files. Enforced via allow-list — no `editFiles` tool.

### Module Worker

- **Used in**: Parallel Fan-out / Fan-in, Map-Reduce, Incremental Migration
- **Tools**: `['search', 'editFiles', 'terminalLastCommand', 'codebase']`
- **Role**: Processes a single independent unit (module, file, or service)
  in isolation. Workers cannot see other workers' outputs. The shared
  output contract from the `parallel-contract` skill standardizes results.

### Merge / Reducer Agent

- **Used in**: Parallel Fan-out / Fan-in, Map-Reduce
- **Tools**: `['search', 'editFiles', 'codebase']`
- **Role**: Reconciles results from multiple parallel workers into a
  unified output. Resolves conflicts using project conventions.

### Critic / Reviewer

- **Used in**: Self-Reflection Loop, PR Review Pipeline
- **Tools**: `['codebase', 'search']` (read-only)
- **Role**: Evaluates code quality against a rubric and returns a
  structured score. Used as a loop gate (Self-Reflection) or pipeline
  stage (PR Review).

### Parent Orchestrator

- **Used in**: Sequential Pipeline, Fan-out / Fan-in, Self-Reflection,
  Explore-then-Implement, Incremental Migration, Contract Testing,
  PR Review Pipeline, Map-Reduce
- **Tools**: `['agent', 'search', 'terminalLastCommand']`
- **Role**: Coordinates sub-agents, enforces ordering and gating logic,
  and aggregates results. In Copilot, gating logic that would be handled
  by hooks in other systems is encoded in the orchestrator's prompt.

### Proposer / Executor Pair

- **Used in**: Human-in-the-Loop, Sequential Pipeline (handoff variant)
- **Mechanism**: Handoffs with `send: false`
- **Role**: Proposer produces a plan and waits for human approval.
  Executor acts only on the approved plan. The `send: false` flag
  ensures deterministic, UI-driven approval checkpoints.

## :compass: Composition Guidelines

### When to Use Each Pattern

```mermaid
graph TD
    START["🎯 New Task"] --> Q1{"Can stages run<br/>independently?"}
    Q1 -->|No| Q2{"Need human<br/>approval gates?"}
    Q1 -->|Yes| Q3{"Processing a<br/>list of items?"}

    Q2 -->|Yes| HITL["👤 Human-in-the-Loop"]
    Q2 -->|No| Q4{"Quality-gated<br/>iteration needed?"}

    Q4 -->|Yes| SELF["🔄 Self-Reflection Loop"]
    Q4 -->|No| Q5{"Unfamiliar<br/>codebase?"}

    Q5 -->|Yes| EXPLORE["🔍 Explore-then-Implement"]
    Q5 -->|No| SEQ["⛓️ Sequential Pipeline"]

    Q3 -->|Yes| Q6{"Need aggregated<br/>summary?"}
    Q3 -->|No| FANOUT["🔀 Fan-out / Fan-in"]

    Q6 -->|Yes| MAPRED["📊 Map-Reduce"]
    Q6 -->|No| FANOUT

    START --> Q7{"Operational<br/>task type?"}

    Q7 -->|Migration| MIGRATE["📦 Incremental Migration"]
    Q7 -->|API check| CONTRACT["🤝 Contract Testing"]
    Q7 -->|Scaffolding| TEMPLATE["🏗️ Template Instantiation"]
    Q7 -->|Incident| POSTMORTEM["📋 Postmortem Assistant"]
    Q7 -->|Code review| PRREVIEW["🔎 PR Review Pipeline"]
    Q7 -->|CI failure| TRIAGE["🚨 Build Failure Triage"]
    Q7 -->|Config drift| PARITY["⚖️ Environment Parity Check"]
```

### Sequential Pipeline

- **Use when**: A multi-stage build must execute in strict order
  (e.g., schema :arrow_right: entity :arrow_right: API :arrow_right: UI :arrow_right: tests)
- **Key trait**: Each stage's output is the next stage's input;
  failure at any stage blocks downstream
- **Agent type**: Parent orchestrator + 5 specialized sub-agents,
  or a handoff chain for human-gated stages
- **Skill**: `pipeline-standards`

### Parallel Fan-out / Fan-in

- **Use when**: Work decomposes into independent units that can run
  concurrently (e.g., lint every module, update every config file)
- **Key trait**: No dependencies between workers;
  a merge step reconciles results
- **Agent type**: Coordinator + N Module Workers + Merge Agent
- **Skill**: `parallel-contract`

### Self-Reflection Loop

- **Use when**: Output quality must meet a measurable threshold before
  delivery (e.g., code review score :greq: 4/5)
- **Key trait**: Generate :arrow_right: critique :arrow_right: revise cycle with max iterations
- **Agent type**: Generator parent + read-only Critic sub-agent
- **Skill**: `quality-rubric`

### Map-Reduce

- **Use when**: Batch-processing a list where each item is independent
  and results must be aggregated into a unified report
- **Key trait**: Generalization of Fan-out — adds an explicit reduce step
- **Agent type**: Coordinator + Item Workers + Result Reducer
- **Skill**: `parallel-contract`

### Human-in-the-Loop

- **Use when**: Changes are risky, irreversible, or affect shared
  infrastructure and require explicit human sign-off
- **Key trait**: `send: false` handoffs create deterministic approval
  checkpoints in the VS Code UI
- **Agent type**: Proposer + Executor (handoff pair)
- **Prompt**: `/safe-execute`

### Explore-then-Implement

- **Use when**: Working in an unfamiliar codebase where understanding
  existing patterns is essential before writing code
- **Key trait**: Read-only research phase precedes any file modifications
- **Agent type**: Parent + Researcher (read-only) + Implementer (write)
- **Prompt**: `/explore-and-build`

### Incremental Migration

- **Use when**: Migrating a codebase module-by-module where the build
  must never be broken between modules
- **Key trait**: Sequential per-module processing with test gates
  after each module
- **Agent type**: Migration Coordinator + Module Migrator sub-agent
- **Skill**: `migration-patterns`

### Contract Testing

- **Use when**: Verifying API compatibility between frontend consumers
  and backend providers without modifying code
- **Key trait**: Two read-only sub-agents — one extracts contracts,
  the other verifies them against the backend
- **Agent type**: Parent + Contract Extractor + Contract Verifier

### Template Instantiation

- **Use when**: Generating boilerplate files from established project
  conventions (new features, modules, services)
- **Key trait**: Prompt-driven with skill templates; minimal agent
  complexity
- **Agent type**: Standalone prompt file
- **Skill**: `project-scaffold`
- **Prompt**: `/scaffold-feature`

### Postmortem Assistant

- **Use when**: Drafting incident postmortem documents from timelines,
  logs, or alert data
- **Key trait**: Single agent ingests timeline and produces structured
  analysis using a team template
- **Agent type**: Standalone agent
- **Skill**: `postmortem-template`

### PR Review Pipeline

- **Use when**: Running comprehensive automated code reviews across
  security, style, coverage, and quality dimensions
- **Key trait**: Sequential chain of read-only specialist sub-agents
  feeding into a summary writer
- **Agent type**: Orchestrator + 5 specialist sub-agents

### Build Failure Triage

- **Use when**: Diagnosing CI build failures by analyzing logs,
  recent commits, and failing test output
- **Key trait**: Single specialist agent with deep diagnostic
  procedure; often triggered by GitHub Actions on failure
- **Agent type**: Standalone agent
- **Skill**: `ci-debugging`

### Environment Parity Check

- **Use when**: Detecting configuration drift across dev, staging,
  and production environments
- **Key trait**: Single agent diffs environment configs against a
  canonical baseline and flags undocumented divergence
- **Agent type**: Standalone agent
- **Skill**: `env-baseline`

## :link: Cross-References

- [Pattern Catalog Index](../../patterns/00-catalog-index.md) —
  full compatibility assessment for all 33 patterns
- [Skill Catalog](skill-catalog.md) — complete list of reusable skills
- [Agent Architecture](agent-architecture.md) — parent/sub-agent
  mechanics and tool restriction model
- [Instruction Layer](instruction-layer.md) — how `copilot-instructions.md`,
  `.instructions.md`, and `AGENTS.md` provide shared context