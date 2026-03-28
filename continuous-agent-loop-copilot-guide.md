# Continuous Agent Loop — GitHub Copilot Implementation Guide

## Executive Summary

This guide maps the **Continuous Agent Loop Methodology** (originally designed for Claude Code's customization architecture) onto **GitHub Copilot's customization surface** — instructions, skills, custom agents, hooks, and the Copilot SDK. It synthesizes three source documents: the loop methodology (which defines the five-pillar autonomous development pattern), the Copilot architecture reference (which defines the six instruction types, agent skills, custom agents with handoffs/sub-agents, and hooks), and the workflow patterns catalogue (which provides 11 categories of reusable agentic patterns).

The primary structural decision: because Copilot lacks Claude Code's **Stop hook** (the component that *is* the loop engine in the original methodology), this guide implements the outer loop through **two complementary strategies** — (1) a Copilot SDK programmatic session controller for fully autonomous loops, and (2) a handoff-chain pattern for human-supervised iterative development. Both strategies preserve the methodology's five pillars: deterministic context allocation, file-based state persistence, backpressure, autonomous task selection, and completion/safety bounds.

---

## Source Document Analysis

### 1. Continuous Agent Loop Methodology — Key Extractions

#### Core Loop Phases

| Phase | Description | Key Operations |
|-------|-------------|----------------|
| **Context Loading** | Every iteration loads the same deterministic set of files | PROMPT.md, fix_plan.md, specs/*, CLAUDE.md, AGENTS.md |
| **Task Selection** | Agent reads plan file and autonomously selects highest-priority incomplete task | Parse fix_plan.md, identify `[ ]` items, reason about dependencies |
| **Pre-Implementation Search** | Verify the feature is NOT already implemented (prevents #1 failure mode) | Read-only codebase search via sub-agent |
| **Implementation** | Implement ONE task per iteration, using sub-agents for expensive operations | Write code, delegate search/test to sub-agents to preserve context |
| **Backpressure Validation** | Automated gates reject invalid work: tests, lint, typecheck, build, LLM-as-judge | PostToolUse hooks (deterministic, zero-token) + sub-agents (subjective) |
| **State Mutation** | Update plan file, commit code, log progress | Mark task `[x]` in fix_plan.md, git commit |
| **Completion Check** | Determine whether to continue or terminate | Emit completion promise if ALL done; otherwise exit for loop restart |

#### Decision Points and Exit Conditions

| Condition | Action |
|-----------|--------|
| All tasks in fix_plan.md marked `[x]` AND all tests pass | Emit `<promise>COMPLETE</promise>` → loop terminates |
| Max iterations exceeded | Loop terminates (safety bound) |
| Max cost/tokens exceeded | Loop terminates (budget ceiling) |
| Max consecutive same-error threshold (3+) | Loop terminates (stuck detection) |
| Task blocked / needs human decision | Skip task, continue to next; or exit with status report |

#### Tool-Use Patterns

| Pattern | Purpose | Original Component |
|---------|---------|-------------------|
| Read-only researcher sub-agent | Codebase search without context inflation | `.claude/agents/loop-researcher.md` |
| Test-summarizer sub-agent | Run tests, return structured JSON only | `.claude/agents/test-summarizer.md` |
| LLM-as-judge sub-agent | Subjective quality scoring | `.claude/agents/quality-judge.md` |
| PostToolUse lint/typecheck hook | Zero-token deterministic backpressure | `.claude/hooks/backpressure-on-write.sh` |
| PostToolUse auto-commit hook | Git commit on passing tests | `.claude/hooks/auto-commit-on-green.sh` |
| PreToolUse safety hook | Block dangerous commands | `.claude/hooks/loop-safety.sh` |
| Stop hook (loop controller) | **THE loop engine** — intercept exit, check completion, restart | `.claude/hooks/loop-controller.sh` |

#### Memory and Context Management

| Strategy | Mechanism |
|----------|-----------|
| Inter-iteration memory | Git history + plan file mutations + progress logs (file-based, not conversation-based) |
| Intra-iteration context preservation | Sub-agents isolate expensive operations (search, test output) from primary context window |
| Convention persistence | CLAUDE.md / AGENTS.md loaded every iteration (always-on) |
| Task-specific knowledge | Specification files in `specs/` (loaded on-demand) |

---

### 2. GitHub Copilot Customization Architecture — Relevant Capabilities

#### Available Artifact Types

| Artifact | File Location | Loading | Token Cost | Best For |
|----------|--------------|---------|------------|----------|
| `copilot-instructions.md` | `.github/copilot-instructions.md` | Always-on | 200–500 tokens | Global conventions (5–15 rules) |
| Path-specific instructions | `.github/instructions/*.instructions.md` | Conditional (glob) | 100–300 tokens | Language/framework rules |
| `AGENTS.md` | Project root | During agent operation | 200–500 tokens | Autonomous agent operational procedures |
| Model-specific (`CLAUDE.md`) | Project root | When model active | Variable | Model-specific guidance |
| Agent Skills (`SKILL.md`) | `.github/skills/*/SKILL.md` | On-demand (description match) | <500 tokens body | Task-specific workflows + scripts |
| Custom Agents (`.agent.md`) | `.github/agents/*.agent.md` | User-selected or delegated | Up to 30K chars | Specialized roles with tool restrictions |
| Prompt Files (`.prompt.md`) | `.github/prompts/*.prompt.md` | User-invoked (/command) | On-demand | Repeatable task workflows |
| Hooks | `.vscode/settings.json` or event config | Lifecycle triggers | **0 tokens** | Security, automation, deterministic gates |

#### Copilot Orchestration Mechanisms

**Handoffs** (User-Driven Transitions):
- Agent completes → handoff button appears → user clicks to switch agents
- Carries conversation context to the target agent
- Requires explicit human confirmation (unless `send: true`)
- Unlimited depth (users can switch back and forth)

**Sub-agents** (Programmatic Delegation):
- Parent agent invokes sub-agent programmatically via `tools: ['agent']`
- Sub-agent runs in isolated context (does not see parent's full history)
- **Single-level depth only** — sub-agents cannot invoke sub-agents
- Results return to parent agent transparently

**Hooks** (Deterministic Code Execution):
- `PreToolUse` — before a tool invocation (permission checks, validation)
- `PostToolUse` — after a tool invocation (lint, format, logging)
- `PermissionRequest` — when a permission dialog appears
- `SessionStart` / `SessionEnd` — session lifecycle
- `OnError` — error handling
- **Zero token cost** — bypass LLM entirely

#### Critical Gap: No Stop Hook Equivalent

Copilot's hook system is **event-level** (git operations, session lifecycle), not **tool-level** with exit interception. There is no direct equivalent to Claude Code's Stop hook that can:
- Intercept the agent's exit attempt
- Read session output for completion signals
- Block exit and re-inject the prompt

This is the fundamental architectural gap this guide must bridge.

#### Copilot SDK Capabilities

The Copilot SDK wraps the CLI's agent runtime as a programmatic library. It provides:
- `session.instructions` — inject instructions programmatically
- `session.skill_directories` — specify skills per session
- `session.customAgents` — register agents including sub-agent whitelists
- `session.on_permission_request` — Permission Handler (equivalent to PreToolUse hooks)
- `session.mcp_servers` — connect external tools
- Full session lifecycle control (create, send, wait, destroy)

**This is the primary mechanism for implementing the outer loop controller.**

---

### 3. Workflow Patterns — Applicable Patterns

| Pattern | Category | Direct Translation? | Copilot Mapping |
|---------|----------|---------------------|-----------------|
| Sequential pipeline | Pipeline & Ordering | ✅ Direct | Handoff chain or sub-agent sequence in `.agent.md` |
| Self-reflection loop | Pipeline & Ordering | ⚠️ Adaptation needed | Sub-agent review loop (Quality Coder pattern from Ch. 4.6) |
| Parallel fan-out / fan-in | Pipeline & Ordering | ✅ Direct | Multiple sub-agents invoked by parent agent |
| Human-in-the-loop approval | Gating & Approval | ✅ Direct | Handoff with `send: false` |
| Cost-threshold gate | Gating & Approval | ⚠️ Adaptation needed | SDK Permission Handler + PreToolUse hook |
| Explore-then-implement | Research & Discovery | ✅ Direct | Read-only researcher sub-agent + write-capable implementer |
| Incremental migration | Refactoring & Migration | ⚠️ Adaptation needed | SDK outer loop with per-module sub-agent invocation |
| Contract testing | Validation & Verification | ✅ Direct | Two sub-agents: contract generator + contract verifier |
| Template instantiation | Generation & Scaffolding | ✅ Direct | Prompt file with `$ARGUMENTS` |
| Watchdog loop | Monitoring & Alerting | ❌ Gap | Requires external scheduler (GitHub Actions) |
| PR review pipeline | Review & Audit | ✅ Direct | Sequential read-only sub-agent chain |
| Map-reduce | Orchestration | ⚠️ Adaptation needed | Parent agent fans out to sub-agents; no native reducer hook |

**Key Gap:** The *continuous agent loop* itself — the outer loop that restarts the agent across sessions — has no direct Copilot artifact equivalent. It must be implemented via the **Copilot SDK** (programmatic) or **GitHub Actions** (CI-triggered).

---

## Execution Model Mapping

### Fundamental Model Differences

| Dimension | Claude Code Continuous Loop | GitHub Copilot |
|-----------|----------------------------|----------------|
| Execution model | Persistent outer loop; agent exits and restarts with fresh context | Event-triggered; user-paced or SDK-controlled |
| Loop engine | Stop hook (exit code 2 blocks exit) | **No equivalent** — must use SDK session management or GitHub Actions |
| State between iterations | File-based (git, plan files, progress logs) | Same mechanism available (git, plan files) |
| Context reset | Automatic on session restart | Automatic per SDK session; or via sub-agent isolation |
| Agent autonomy | Fully autonomous within safety bounds | Sub-agents are autonomous; handoffs require user action |
| Tool-level hooks | PreToolUse, PostToolUse, Stop (fine-grained) | PreToolUse, PostToolUse (event-level); PermissionRequest |

### Phase-to-Artifact Mapping

| Loop Phase | Copilot Artifact | Mapping Rationale | Confidence |
|------------|------------------|-------------------|------------|
| **Conventions / Memory** | `copilot-instructions.md` + `AGENTS.md` | Always-on instructions = conventions loaded every session. Direct 1:1 mapping. | **High** — identical loading semantics |
| **Task-specific knowledge** | Agent Skills (`.github/skills/*/SKILL.md`) | On-demand loading matches specs/references pattern. Skill body loaded only when relevant. | **High** — progressive disclosure model matches |
| **Stable prompt (PROMPT.md)** | Prompt File (`.github/prompts/ralph-loop.prompt.md`) | User-invokable via `/ralph-loop`; accepts `$ARGUMENTS` for configuration. | **High** — direct equivalent for user-triggered workflows |
| **Codebase researcher** | Custom Agent sub-agent (`.github/agents/researcher.agent.md`) | Read-only sub-agent with `tools: ['codebase', 'search']`. Isolated context preserves parent's window. | **High** — identical to Copilot's sub-agent design |
| **Test summarizer** | Custom Agent sub-agent (`.github/agents/test-runner.agent.md`) | Sub-agent runs tests in isolated context, returns structured summary. | **High** — same pattern as researcher |
| **LLM-as-judge** | Custom Agent sub-agent (`.github/agents/quality-judge.agent.md`) | Read-only sub-agent with different model for review diversity. | **High** — Copilot supports per-agent model selection |
| **Backpressure (lint/typecheck)** | PostToolUse hooks | Zero-token deterministic checks after writes. Copilot hooks support this. | **Medium** — Copilot hook granularity is event-level, not tool-specific like Claude Code |
| **Safety boundaries** | PreToolUse hooks + Permission Handler (SDK) | Block dangerous commands before execution. SDK Permission Handler provides allowlist/blocklist. | **High** — direct equivalent |
| **Loop controller (Stop hook)** | **Copilot SDK session loop** | No native Copilot artifact. SDK `createSession` → `sendAndWait` → check result → loop. | **Medium** — requires custom application code outside Copilot's declarative config |
| **Human-supervised iteration** | Handoff chain (`.agent.md` + `handoffs`) | For non-autonomous workflows: Plan → Implement → Review → (repeat). User clicks through stages. | **High** — native Copilot mechanism |
| **Completion signaling** | Plan file inspection + agent output parsing | Agent checks fix_plan.md; SDK application parses response for completion promise. | **Medium** — requires coordination between agent prompt and SDK application logic |

---

## Phase-by-Phase Implementation Plan

### Strategy Selection

This guide provides **two implementation strategies** for the outer loop, because the original methodology's Stop hook has no single Copilot equivalent:

| Strategy | Mechanism | Autonomy Level | Best For |
|----------|-----------|----------------|----------|
| **Strategy A: SDK-Controlled Loop** | Copilot SDK application manages session lifecycle programmatically | Fully autonomous | CI/CD pipelines, overnight builds, "walk-away" development |
| **Strategy B: Handoff-Chain Loop** | Custom agents with handoff buttons; user clicks to advance | Human-supervised | Interactive development, learning, high-stakes changes |

Both strategies share the same supporting artifacts (instructions, skills, sub-agents, hooks). The difference is **how the outer loop is driven**.

---

### Phase 0: Project Conventions (Memory Layer)

> **Methodology Pillar:** Deterministic Context Allocation
> **Copilot Artifact:** `copilot-instructions.md` + `AGENTS.md`

These files are loaded every session, providing the stable foundation.

#### File: `.github/copilot-instructions.md`

**Purpose:** Global coding standards loaded unconditionally into every Copilot interaction.

```markdown
# Project Standards

## Tech Stack
- Use TypeScript strict mode for all .ts/.tsx files
- Use Python 3.12+ with type hints for all .py files
- Prefer pnpm over npm for package management

## Code Quality
- All API endpoints must include OpenAPI annotations
- Write unit tests for every new function (pytest / vitest)
- Follow conventional commits format
- Never commit secrets or API keys

## Loop-Aware Conventions
- NEVER assume a feature is not implemented — always search the codebase first
- Commit after each successfully tested change with a descriptive message
- If tests fail, fix the failure before moving to the next task
- Do not accumulate large diffs — commit incrementally
- One task per iteration — do not attempt multiple plan items in a single pass

## Explicit Anti-patterns
- Do not use `any` type (use `unknown` and narrow)
- Do not duplicate existing utilities — search before implementing
- Do not skip tests — every feature must have passing tests before commit
```

> **Token budget:** ~250 tokens. Stays within the recommended 200–500 token range.
> **Confidence:** **High** — direct 1:1 mapping from CLAUDE.md conventions.

#### File: `AGENTS.md`

**Purpose:** Operational procedures for autonomous coding agent operation.

```markdown
# AGENTS.md

## Project Overview
[Brief description of the project]

## Build & Test Commands
- Install: `pnpm install`
- Build: `pnpm build`
- Test (all): `pnpm test`
- Test (single): `pnpm test -- <file>`
- Lint: `pnpm lint:fix`
- Typecheck: `pnpm typecheck`

## Autonomous Loop Protocol
When operating in a continuous loop:
1. Read `fix_plan.md` to identify the next incomplete task
2. Search the codebase before implementing — do not assume anything is missing
3. Implement ONE task per iteration
4. Run the full test suite after implementation
5. Commit only when all tests pass
6. Update the task status in `fix_plan.md` to `[x]`
7. If all tasks are complete, emit the completion signal

## Completion Signal
When ALL tasks in fix_plan.md are complete and all tests pass:
Output exactly: `<promise>COMPLETE</promise>`
This signals the outer loop to terminate.

## Before Committing
1. Run all tests and ensure they pass
2. Run lint and fix any issues
3. Use conventional commit format: `ralph: <description>`
```

> **Confidence:** **High** — AGENTS.md is natively supported by Copilot for autonomous agent operation.

---

### Phase 1: Plan File and Specifications (State Persistence Layer)

> **Methodology Pillar:** File-Based State Persistence + Autonomous Task Selection
> **Copilot Artifact:** Plain files (not Copilot-specific artifacts) + initialization prompt

#### File: `fix_plan.md` (Project Root)

The agent's work queue. Identical format to the original methodology — this is a plain Markdown file, not a Copilot artifact.

```markdown
# Fix Plan

> Generated: 2026-03-28
> Last updated by: ralph iteration 0

## Phase 1: Foundation (Priority: Critical)
- [ ] Initialize project structure and configuration
- [ ] Set up database schema with Drizzle ORM
- [ ] Create base repository layer with CRUD operations
- [ ] Implement input validation middleware using Zod
- [ ] Set up error handling with Result<T, E> pattern

## Phase 2: Authentication (Priority: High)
- [ ] JWT token generation and verification service
- [ ] Login and registration endpoints
- [ ] Password hashing with bcrypt
- [ ] Auth middleware for protected routes
- [ ] Refresh token rotation

## Phase 3: Core API (Priority: High)
- [ ] User profile CRUD endpoints
- [ ] Resource listing with pagination and filtering
- [ ] Resource creation with validation
- [ ] Resource update (partial and full)
- [ ] Resource deletion (soft delete)

## Phase 4: Quality & Polish (Priority: Medium)
- [ ] OpenAPI documentation generation
- [ ] Rate limiting middleware
- [ ] Request logging and correlation IDs
- [ ] Health check endpoint
- [ ] Error response standardization

## Blocked / Needs Human Decision
- [ ] OAuth2 provider selection (Google vs GitHub vs both?) — BLOCKED: awaiting input
```

#### Directory: `specs/`

Detailed specifications per feature, loaded on-demand by skills or agent prompts.

```
specs/
├── auth.md           ← JWT auth spec
├── validation.md     ← Input validation rules
├── pagination.md     ← Cursor-based pagination contract
└── error-handling.md ← Result<T,E> pattern, error codes
```

> **Confidence:** **High** — file-based state persistence works identically in both environments.

---

### Phase 2: Sub-agents (Context Management Layer)

> **Methodology Pillar:** Context Preservation via Isolated Execution
> **Copilot Artifact:** Custom Agents (`.github/agents/*.agent.md`) with sub-agent configuration
> **Workflow Pattern Applied:** Explore-then-implement, Self-reflection loop

#### File: `.github/agents/researcher.agent.md`

**Purpose:** Read-only codebase search to prevent duplicate implementations (#1 loop failure mode).

```yaml
---
name: Researcher
description: >
  Searches the codebase to determine if a feature, function, or pattern
  already exists before implementation. Use EVERY TIME before writing new
  code to prevent duplicate implementations — the most common failure mode
  in iterative development loops.
tools: ['codebase', 'search', 'fetch', 'usages']
model: ['Claude Sonnet 4.5', 'GPT-4.1']
---

You are a codebase search specialist operating in an iterative development workflow.

Your ONLY job: determine whether a given feature, function, or pattern already
exists in the codebase. Search thoroughly using:
1. Code search for exact string/symbol matches
2. File tree exploration for structural patterns
3. Test files for existing test coverage
4. Usages search for how existing APIs are consumed

Return a structured report:
- **FOUND:** [list of existing implementations with file paths and line numbers]
- **NOT_FOUND:** [confirmation that thorough search found nothing]
- **PARTIAL:** [existing code that partially covers the requirement]

Be extremely thorough. False negatives (reporting "not found" when it exists)
cause the most damaging failure mode: duplicate implementations that conflict
with each other and break the build.
```

> **Confidence:** **High** — direct mapping. Copilot sub-agents support `tools` whitelists and isolated context.

#### File: `.github/agents/test-runner.agent.md`

**Purpose:** Run tests in isolated context, return structured JSON summary to preserve parent's context window.

```yaml
---
name: TestRunner
description: >
  Runs the project test suite and produces a structured summary of results.
  Use instead of running tests directly in the main agent to avoid test
  output consuming the primary context window — critical for long-running
  iterative workflows.
tools: ['terminalLastCommand', 'codebase']
model: ['Claude Sonnet 4.5', 'GPT-4.1']
---

Run the project test suite and return a structured JSON summary:

```json
{
  "passed": <number>,
  "failed": <number>,
  "skipped": <number>,
  "errors": <number>,
  "failures": [
    {
      "test": "<test name>",
      "file": "<file path>",
      "message": "<failure message (first 200 chars)>",
      "type": "assertion|runtime|timeout"
    }
  ],
  "all_passing": <boolean>
}
```

Run the test command specified in the project's AGENTS.md file.

Do NOT output the full test log. Only output the structured summary.
This preserves the parent agent's context window for implementation work.
```

> **Confidence:** **High** — same sub-agent pattern.
> **Note:** Tool name `terminalLastCommand` is Copilot-specific; the equivalent in Claude Code is `Bash`. Verify exact tool name against your Copilot version.

#### File: `.github/agents/quality-judge.agent.md`

**Purpose:** LLM-as-judge for subjective quality scoring (additional backpressure layer).

```yaml
---
name: QualityJudge
description: >
  Evaluates code quality against subjective criteria that resist programmatic
  checking: naming clarity, API ergonomics, separation of concerns, error
  handling quality. Use as an additional quality gate in iterative workflows.
tools: ['codebase', 'search']
model: ['Claude Opus 4.5', 'GPT-5.2']
---

You are a code quality judge operating as a quality gate. Review the provided
code changes and score 1–5 on:

1. **Naming clarity** — Are names self-documenting?
2. **Separation of concerns** — Is business logic properly isolated?
3. **API ergonomics** — Is the public interface intuitive?
4. **Error handling** — Are edge cases covered?
5. **Testability** — Is the code structured for easy testing?

Return JSON:
```json
{
  "scores": { "naming": N, "separation": N, "api": N, "errors": N, "testability": N },
  "overall": N,
  "pass": true/false,
  "issues": [
    { "severity": "high|medium|low", "file": "...", "line": N, "description": "..." }
  ]
}
```

A score of 4/5 or higher overall is required to pass.
Be rigorous. This gate prevents low-quality code from accumulating across
many iterations.
```

> **Confidence:** **High** — Copilot supports per-agent model selection, enabling review diversity (different model judges implementation).

---

### Phase 3: Orchestrator Agent (The Loop Body)

> **Methodology Pillar:** All five pillars converge here
> **Copilot Artifact:** Custom Agent (`.agent.md`) with sub-agent orchestration
> **Workflow Pattern Applied:** Sub-agent-enhanced loop, Plan-driven autonomous development

This is the **primary agent** that executes one iteration of the loop. It reads the plan, delegates to sub-agents, implements one task, validates, and commits.

#### File: `.github/agents/ralph-iterator.agent.md`

```yaml
---
name: RalphIterator
description: >
  Executes one iteration of a continuous development loop. Reads fix_plan.md,
  selects the highest-priority incomplete task, verifies it isn't already
  implemented, implements it, runs tests, and commits. Use when operating
  in an autonomous iterative development workflow.
tools: ['agent', 'editFiles', 'terminalLastCommand', 'search', 'codebase', 'fetch']
agents: ['Researcher', 'TestRunner', 'QualityJudge']
model: ['Claude Sonnet 4.5', 'GPT-4.1']
---

# Continuous Agent Loop — Single Iteration Protocol

You are operating as one iteration of a continuous development loop. Your
previous work persists in files and git history. Follow this protocol exactly.

## Step 1: Read the Plan
Read `fix_plan.md` to see all tasks and their current status.
Identify the highest-priority incomplete task (marked `[ ]`).
If ALL tasks are marked `[x]`, proceed to Step 7.

## Step 2: Search Before Implementing
Use the **Researcher** agent to verify the feature is NOT already implemented.
Pass it the task description and key terms.
If the Researcher reports FOUND, update fix_plan.md to mark the task `[x]`
and return to Step 1 to select the next task.

## Step 3: Implement ONE Task
Implement ONLY the single highest-priority incomplete task.
Follow the project's coding conventions from copilot-instructions.md.
If a specification exists in `specs/`, read it first.

## Step 4: Run Backpressure Validation
Use the **TestRunner** agent to run the full test suite.
Parse its JSON response:
- If `all_passing` is true → proceed to Step 5
- If `all_passing` is false → fix the failures, then re-run TestRunner
- Repeat until tests pass (max 3 fix attempts per task)

## Step 5: Update Plan and Commit
1. Mark the completed task as `[x]` in `fix_plan.md`
2. Stage all changes: run `git add -A`
3. Commit: `git commit -m "ralph: <brief description>"`

## Step 6: Quality Check (Optional — for high-quality-bar projects)
Use the **QualityJudge** agent to review the changes.
If `pass` is false and `overall` < 4, address high-severity issues and re-commit.

## Step 7: Check Completion
Read `fix_plan.md` one final time.
If ALL tasks are marked `[x]` AND tests are passing:
Output exactly: `<promise>COMPLETE</promise>`

If tasks remain, output a brief summary of what was completed this iteration
and what the next priority task is.

## Context Preservation Rules
- Do NOT run test suites directly — use the TestRunner agent
- Do NOT search large codebases directly — use the Researcher agent
- Your primary context window is for IMPLEMENTATION only
- Delegate search, test, and analysis to sub-agents
```

> **Confidence:** **High** — uses Copilot's native sub-agent orchestration pattern (Ch. 4.6 Quality Coder example).
> **Token note:** This agent prompt is ~1,800 characters, well within the 30,000 character limit.

---

### Phase 4: Human-Supervised Loop (Strategy B — Handoff Chain)

> **Methodology Pillar:** Completion & Safety Bounds (human-gated variant)
> **Copilot Artifact:** Custom Agents with handoff configuration
> **Workflow Pattern Applied:** Human-in-the-loop approval, Staged rollout gate

For teams that want human review between iterations, the handoff chain provides a deterministic UI mechanism.

#### File: `.github/agents/ralph-planner.agent.md`

```yaml
---
name: RalphPlanner
description: >
  Reads fix_plan.md and presents the next task to implement. Starting point
  of the human-supervised iterative development loop.
tools: ['codebase', 'search', 'fetch']
model: ['Claude Sonnet 4.5', 'GPT-4.1']
handoffs:
  - label: "Implement Next Task"
    agent: RalphIterator
    prompt: "Implement the highest-priority incomplete task from fix_plan.md."
    send: false
---

You are a planning specialist in an iterative development loop.

1. Read `fix_plan.md` and identify ALL incomplete tasks (`[ ]`)
2. Read any relevant specifications from `specs/`
3. Present to the user:
   - Progress summary: X of Y tasks complete
   - Next recommended task (highest priority)
   - Brief rationale for the recommendation
   - Any blocked tasks requiring human decision
4. Wait for the user to click "Implement Next Task" to proceed
```

#### File: `.github/agents/ralph-reviewer.agent.md`

```yaml
---
name: RalphReviewer
description: >
  Reviews the implementation from the previous iteration and decides whether
  to continue the loop or request changes.
tools: ['codebase', 'search', 'agent']
agents: ['TestRunner', 'QualityJudge']
model: ['Claude Opus 4.5']
handoffs:
  - label: "Continue to Next Task"
    agent: RalphPlanner
    prompt: "Show me the next task to implement."
    send: false
  - label: "Fix Issues"
    agent: RalphIterator
    prompt: "Fix the issues identified in the review."
    send: false
---

You are a code reviewer in an iterative development loop.

1. Use the TestRunner agent to verify all tests pass
2. Use the QualityJudge agent to evaluate code quality
3. Review the most recent git commit(s) since the last review
4. Present findings:
   - Test results summary
   - Quality score
   - Issues found (if any)
   - Recommendation: "Continue" or "Fix first"
```

**Handoff workflow:**

```
User selects @RalphPlanner → Planner shows next task + progress
    ↓ User clicks [Implement Next Task]
RalphIterator implements one task → commits
    ↓ Automatic or user-triggered
RalphReviewer checks tests + quality → presents findings
    ↓ User clicks [Continue to Next Task] or [Fix Issues]
RalphPlanner or RalphIterator receives context → cycle repeats
```

> **Confidence:** **High** — uses Copilot's native handoff mechanism exactly as designed.
> **Trade-off:** Requires human clicks between iterations. Not suitable for "walk away" autonomous development.

---

### Phase 5: Autonomous Loop Controller (Strategy A — SDK)

> **Methodology Pillar:** Completion & Safety Bounds (autonomous variant)
> **Copilot Artifact:** Copilot SDK application
> **Workflow Pattern Applied:** Basic autonomous loop, Watchdog loop

This is the equivalent of Claude Code's Stop hook — but implemented as a programmatic application using the Copilot SDK.

#### File: `tools/ralph-loop-controller.py`

```python
"""
Continuous Agent Loop Controller — Copilot SDK Implementation

Equivalent to Claude Code's Stop hook (loop-controller.sh).
This script manages the outer loop: creates sessions, sends the prompt,
checks for completion, and iterates until done or safety bounds exceeded.
"""

import asyncio
import json
import time
import os
from datetime import datetime, timezone
from copilot import CopilotClient


# ── Configuration ──

STATE_FILE = ".ralph/state.json"
PROMPT_FILE = "PROMPT.md"
PLAN_FILE = "fix_plan.md"
DEFAULT_MAX_ITERATIONS = 100
DEFAULT_MAX_COST_USD = 50.0
DEFAULT_MAX_RUNTIME_SECONDS = 14400  # 4 hours
DEFAULT_COMPLETION_PROMISE = "COMPLETE"


# ── Permission Handler: controlled access ──

def permission_handler(request, context):
    """
    SDK equivalent of PreToolUse hooks.
    Allowlist strategy with safety blocks.
    """
    # Read operations: always allow
    if request["kind"] in ["read", "search"]:
        return {"kind": "approved"}

    # Shell commands: allowlist
    if request["kind"] == "shell":
        cmd = context.get("command", "")
        allowed_prefixes = [
            "pnpm test", "pnpm lint", "pnpm build", "pnpm typecheck",
            "npm test", "npx tsc", "npx eslint",
            "pytest", "mypy", "ruff",
            "git log", "git diff", "git add", "git commit", "git status",
            "cat", "grep", "rg", "find", "wc", "head", "tail", "jq", "mkdir",
        ]
        if any(cmd.strip().startswith(prefix) for prefix in allowed_prefixes):
            return {"kind": "approved"}

        # Blocklist: dangerous patterns
        dangerous = ["rm -rf /", "sudo", "git push --force", "curl | bash"]
        if any(pattern in cmd for pattern in dangerous):
            return {"kind": "denied"}

    # File writes: allow (backpressure hooks handle validation)
    if request["kind"] == "write":
        return {"kind": "approved"}

    # Default: deny unknown operations
    return {"kind": "denied"}


# ── State Management ──

def load_state():
    """Load or initialize loop state."""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    
    os.makedirs(".ralph", exist_ok=True)
    state = {
        "iteration": 0,
        "max_iterations": DEFAULT_MAX_ITERATIONS,
        "max_cost_usd": DEFAULT_MAX_COST_USD,
        "max_runtime_seconds": DEFAULT_MAX_RUNTIME_SECONDS,
        "completion_promise": DEFAULT_COMPLETION_PROMISE,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "consecutive_errors": 0,
    }
    save_state(state)
    return state


def save_state(state):
    """Persist loop state to disk."""
    os.makedirs(".ralph", exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def log_completion(reason, iteration):
    """Log why the loop terminated."""
    entry = {
        "reason": reason,
        "iteration": iteration,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    log_path = ".ralph/completions.log"
    with open(log_path, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Loop terminated: {reason} at iteration {iteration}")


# ── Prompt Construction ──

def build_prompt():
    """
    Construct the iteration prompt from PROMPT.md and plan context.
    This is the deterministic context allocation — same files every iteration.
    """
    prompt_parts = []

    # Load stable task description
    if os.path.exists(PROMPT_FILE):
        with open(PROMPT_FILE, "r") as f:
            prompt_parts.append(f.read())

    # Load current plan state
    if os.path.exists(PLAN_FILE):
        with open(PLAN_FILE, "r") as f:
            prompt_parts.append(f"\n\n## Current Plan State\n\n{f.read()}")

    # Add iteration context
    state = load_state()
    prompt_parts.append(
        f"\n\n## Iteration Context\n"
        f"- Current iteration: {state['iteration'] + 1} of {state['max_iterations']}\n"
        f"- Completion promise: output `<promise>{state['completion_promise']}</promise>` "
        f"when ALL tasks are done and tests pass.\n"
    )

    return "\n".join(prompt_parts)


# ── Main Loop ──

async def run_loop():
    """
    The outer loop controller.
    Equivalent to Claude Code's Stop hook (loop-controller.sh).
    """
    client = CopilotClient()
    await client.start()

    state = load_state()
    start_time = time.time()

    print(f"Starting continuous agent loop (max {state['max_iterations']} iterations)")

    while True:
        state = load_state()
        iteration = state["iteration"] + 1

        # ── Safety Bound Checks ──

        # Check 1: Max iterations
        if iteration > state["max_iterations"]:
            log_completion("max_iterations_exceeded", iteration)
            break

        # Check 2: Max runtime
        elapsed = time.time() - start_time
        if elapsed > state["max_runtime_seconds"]:
            log_completion("max_runtime_exceeded", iteration)
            break

        # Check 3: Stuck detection
        if state.get("consecutive_errors", 0) >= 3:
            log_completion("stuck_detected", iteration)
            break

        # ── Execute One Iteration ──

        print(f"\n{'='*60}")
        print(f"Iteration {iteration}/{state['max_iterations']}")
        print(f"{'='*60}")

        # Update iteration counter
        state["iteration"] = iteration
        save_state(state)

        # Create a fresh session (context reset)
        session = await client.create_session({
            "model": "claude-sonnet-4.5",
            "working_directory": os.getcwd(),

            # Instructions loaded from filesystem (copilot-instructions.md, AGENTS.md)
            # are auto-discovered by the CLI from working_directory.

            # Skills: loaded on-demand when task matches description
            "skill_directories": [
                ".github/skills/ralph-loop/SKILL.md",
            ],

            # Permission Handler: safety boundaries
            "on_permission_request": permission_handler,
        })

        # Build and send the iteration prompt
        prompt = build_prompt()

        try:
            result = await session.send_and_wait({"prompt": prompt})
            response_text = result.content if hasattr(result, 'content') else str(result)

            # ── Completion Check ──
            promise_token = f"<promise>{state['completion_promise']}</promise>"
            if promise_token in response_text:
                log_completion("completion_promise_detected", iteration)
                print("\nAll tasks complete! Loop finished successfully.")
                break

            # Reset consecutive errors on successful iteration
            state["consecutive_errors"] = 0
            save_state(state)

            print(f"Iteration {iteration} complete. Tasks remain — continuing loop.")

        except Exception as e:
            print(f"Iteration {iteration} error: {e}")
            state["consecutive_errors"] = state.get("consecutive_errors", 0) + 1
            save_state(state)

    await client.stop()
    print(f"\nLoop finished after {state['iteration']} iterations.")


if __name__ == "__main__":
    asyncio.run(run_loop())
```

> **Confidence:** **Medium** — the SDK API surface is based on the architecture document's examples, but exact method signatures may vary. Verify against current Copilot SDK documentation.
> **Key trade-off:** This requires a custom Python application rather than purely declarative Copilot configuration.

#### GitHub Actions Wrapper (CI-Triggered Loop)

For running the loop in CI (e.g., overnight builds):

```yaml
# .github/workflows/ralph-loop.yml
name: Ralph Continuous Loop
on:
  workflow_dispatch:
    inputs:
      max_iterations:
        description: 'Maximum iterations'
        default: '50'
      max_cost_usd:
        description: 'Maximum cost (USD)'
        default: '30'

jobs:
  loop:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install copilot-sdk
      - name: Initialize loop state
        run: |
          mkdir -p .ralph
          echo '{"iteration":0,"max_iterations":${{ inputs.max_iterations }},"max_cost_usd":${{ inputs.max_cost_usd }},"max_runtime_seconds":14400,"completion_promise":"COMPLETE","started_at":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","consecutive_errors":0}' > .ralph/state.json
      - name: Run loop
        run: python tools/ralph-loop-controller.py
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - name: Push results
        run: |
          git config user.name "ralph-bot"
          git config user.email "ralph@ci.local"
          git push origin HEAD
```

> **Confidence:** **Medium** — depends on Copilot SDK being available in CI environments.

---

### Phase 6: Skills (User-Facing Entry Points)

> **Methodology Pillar:** Deterministic Context Allocation (skill-initiated)
> **Copilot Artifact:** Agent Skills (`.github/skills/*/SKILL.md`)
> **Workflow Pattern Applied:** Template instantiation

#### File: `.github/skills/ralph-loop/SKILL.md`

```yaml
---
name: ralph-loop
description: >
  Instructions for executing one iteration of a continuous autonomous
  development loop. Loaded when the agent operates in iterative mode
  against a fix_plan.md task list. Trigger when asked to "run ralph",
  "iterate on the plan", "implement the next task", or "continue the loop".
---

# Continuous Agent Loop — Iteration Instructions

You are operating in a **continuous autonomous development loop**. Each
iteration starts with fresh context but your previous work persists in
files and git history.

## Protocol

### 1. Read the Plan
Read `fix_plan.md`. Identify the highest-priority incomplete task (`[ ]`).

### 2. Search Before Implementing
Use the Researcher sub-agent to verify the feature is NOT already implemented.

### 3. Implement ONE Task
Implement ONLY the single highest-priority incomplete task.
Read the relevant spec from `specs/` if one exists.

### 4. Validate
Use the TestRunner sub-agent to run the full test suite.
Fix failures before proceeding. Max 3 fix attempts.

### 5. Commit
```bash
git add -A && git commit -m "ralph: <description>"
```

### 6. Update Plan
Mark the completed task as `[x]` in `fix_plan.md`.

### 7. Check Completion
If ALL tasks are `[x]` and tests pass:
Output: `<promise>COMPLETE</promise>`

## Context Rules
- Use Researcher sub-agent for codebase search
- Use TestRunner sub-agent for test execution
- Your primary context is for IMPLEMENTATION only
```

> **Confidence:** **High** — skills are loaded on-demand by description match, preserving tokens when not in loop mode.

#### File: `.github/skills/ralph-init/SKILL.md`

```yaml
---
name: ralph-init
description: >
  Initializes a project for continuous agent loop development. Creates the
  plan file, spec directory, state tracking directory, and initial git commit.
  Trigger when asked to "init ralph", "set up the loop", or "prepare for
  autonomous development".
---

# Initialize Continuous Agent Loop

## 1. Create PROMPT.md
Write a clear task description based on the user's input. Include:
- Project goal (2–3 sentences)
- Key requirements as a numbered list
- Quality criteria
- Completion promise format: `<promise>COMPLETE</promise>`

## 2. Create fix_plan.md
Break the project into small, independently implementable tasks.
Format:
```markdown
# Fix Plan
## Phase 1: [Name] (Priority: Critical)
- [ ] Task 1: [description]
- [ ] Task 2: [description]
## Phase 2: [Name] (Priority: High)
...
```

## 3. Create specs/ directory
For complex features, write one spec file per feature.
Each spec: purpose, API surface, edge cases, test criteria.

## 4. Create .ralph/ state directory
```bash
mkdir -p .ralph
```

## 5. Initial git commit
```bash
git add -A && git commit -m "ralph: initialize continuous agent loop"
```
```

#### File: `.github/skills/ralph-status/SKILL.md`

```yaml
---
name: ralph-status
description: >
  Shows the current status of the continuous agent loop: iteration count,
  tasks complete vs remaining, test results, and recent git history.
  Trigger when asked for "loop status", "ralph status", or "how far along".
---

# Loop Status Report

Gather and display:
1. **Plan progress**: Read `fix_plan.md` — count `[x]` vs `[ ]` tasks
2. **Loop state**: Read `.ralph/state.json` if exists — iteration count, bounds
3. **Test health**: Run test suite and report pass/fail counts
4. **Recent commits**: `git log --oneline -10`
5. **Backpressure events**: Check `.ralph/backpressure.log` if exists

Present as a structured summary.
```

---

### Phase 7: Hooks (Backpressure and Safety Layer)

> **Methodology Pillar:** Backpressure + Safety Bounds
> **Copilot Artifact:** Hooks configuration
> **Workflow Pattern Applied:** Gating & Approval, Validation & Verification

#### Copilot Hook Configuration

Copilot hooks are configured in `.vscode/settings.json` (for VS Code) or the equivalent Copilot configuration file. The hook granularity differs from Claude Code — Copilot hooks trigger on **event types** rather than specific tool names.

**Important limitation:** Copilot's hook system is less granular than Claude Code's. Claude Code hooks match on specific tools (`Write|Edit|MultiEdit`) and specific bash commands (`Bash:test`). Copilot hooks match on broader event categories. The backpressure scripts themselves are identical — the trigger conditions differ.

```json
{
  "github.copilot.hooks": {
    "preToolUse": [
      {
        "event": "shell",
        "command": "bash .github/hooks/loop-safety.sh"
      }
    ],
    "postToolUse": [
      {
        "event": "fileWrite",
        "command": "bash .github/hooks/backpressure-on-write.sh"
      },
      {
        "event": "shell",
        "command": "bash .github/hooks/auto-commit-on-green.sh"
      }
    ]
  }
}
```

> **Confidence:** **Low** — Copilot's exact hook configuration schema in `.vscode/settings.json` is documented at the event level (Ref-15 through Ref-18), but the precise JSON format for `preToolUse`/`postToolUse` matchers may differ. Verify against current Copilot hooks documentation. The hook *scripts* themselves are portable; only the configuration wrapper changes.

#### File: `.github/hooks/loop-safety.sh`

```bash
#!/usr/bin/env bash
# PreToolUse safety hook — block dangerous operations.
# Identical logic to Claude Code version; trigger mechanism differs.

set -euo pipefail

input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command // .command // ""')

# Block dangerous patterns
if echo "$command" | grep -qE 'rm\s+-rf\s+/|sudo\s+rm|git push.*--force|chmod\s+777|>\s*/etc'; then
  echo '{"decision": "block", "reason": "Dangerous command blocked by loop safety hook"}' >&2
  exit 2
fi

# Block deletion of loop state files
if echo "$command" | grep -qE 'rm.*\.ralph/|rm.*fix_plan|rm.*PROMPT\.md|rm.*specs/'; then
  echo '{"decision": "block", "reason": "Cannot delete loop state files"}' >&2
  exit 2
fi

exit 0
```

#### File: `.github/hooks/backpressure-on-write.sh`

```bash
#!/usr/bin/env bash
# PostToolUse hook — lint and typecheck after file writes.
# Creates zero-token backpressure.

set -euo pipefail

input=$(cat)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // .file_path // ""')

if [[ -z "$file_path" ]]; then
  exit 0
fi

errors=""

case "$file_path" in
  *.ts|*.tsx)
    lint_result=$(npx eslint "$file_path" --fix --quiet 2>&1) || errors+="$lint_result\n"
    type_result=$(npx tsc --noEmit 2>&1) || errors+="$type_result\n"
    ;;
  *.py)
    lint_result=$(ruff check "$file_path" --fix 2>&1) || errors+="$lint_result\n"
    type_result=$(mypy "$file_path" 2>&1) || errors+="$type_result\n"
    ;;
esac

if [[ -n "$errors" ]]; then
  mkdir -p .ralph
  echo "{\"file\": \"$file_path\", \"errors\": $(echo -e "$errors" | head -20 | jq -Rs .)}" >> .ralph/backpressure.log
fi

exit 0
```

#### File: `.github/hooks/auto-commit-on-green.sh`

```bash
#!/usr/bin/env bash
# PostToolUse hook — auto-commit when tests pass.

set -euo pipefail

input=$(cat)
tool_input=$(echo "$input" | jq -r '.tool_input.command // .command // ""')

# Only trigger on test commands
if ! echo "$tool_input" | grep -qE '(pnpm test|pytest|cargo test|go test|vitest|npm test)'; then
  exit 0
fi

# Check if command succeeded
exit_code=$(echo "$input" | jq -r '.tool_result.exit_code // .exit_code // 0')
if [[ "$exit_code" -ne 0 ]]; then
  exit 0
fi

# Auto-commit if there are changes
if [[ -n "$(git status --porcelain 2>/dev/null)" ]]; then
  git add -A
  iteration="unknown"
  if [[ -f ".ralph/state.json" ]]; then
    iteration=$(jq -r '.iteration // 0' .ralph/state.json 2>/dev/null || echo "0")
  fi
  git commit -m "ralph: iteration $iteration — tests passing" --no-verify 2>/dev/null || true
fi

exit 0
```

---

### Phase 8: Prompt Files (User-Triggered Workflows)

> **Copilot Artifact:** Prompt Files (`.github/prompts/*.prompt.md`)

Prompt files provide `/command` invocation — the user-facing entry point for starting and managing the loop.

#### File: `.github/prompts/ralph-loop.prompt.md`

```yaml
---
mode: agent
description: >
  Execute one iteration of the continuous development loop. Reads fix_plan.md,
  implements the next task, validates, and commits.
---

You are executing one iteration of a continuous agent loop.

Read fix_plan.md and implement the highest-priority incomplete task.
Follow the protocol defined in the ralph-loop skill.
Use @RalphIterator agent for the implementation if available.

Task context: ${input}
```

#### File: `.github/prompts/ralph-init.prompt.md`

```yaml
---
mode: agent
description: >
  Initialize a project for continuous agent loop development.
---

Initialize the continuous agent loop for this project.
Create PROMPT.md, fix_plan.md, specs/ directory, and .ralph/ state directory.

Project description: ${input}
```

---

## Artifact Dependency Graph

```mermaid
graph TD
    subgraph "Always-On Layer (loaded every session)"
        CI[".github/copilot-instructions.md<br/>Global conventions"]
        AM["AGENTS.md<br/>Agent operational procedures"]
    end

    subgraph "User Entry Points"
        PL["/ralph-loop prompt<br/>.github/prompts/ralph-loop.prompt.md"]
        PI["/ralph-init prompt<br/>.github/prompts/ralph-init.prompt.md"]
        PS["/ralph-status prompt"]
    end

    subgraph "Orchestrator Layer"
        RI["RalphIterator agent<br/>.github/agents/ralph-iterator.agent.md"]
        RP["RalphPlanner agent<br/>(Strategy B: handoff chain)"]
        RR["RalphReviewer agent<br/>(Strategy B: handoff chain)"]
    end

    subgraph "Sub-agent Layer (isolated context)"
        RS["Researcher<br/>Read-only codebase search"]
        TR["TestRunner<br/>Test suite + structured JSON"]
        QJ["QualityJudge<br/>LLM-as-judge scoring"]
    end

    subgraph "Hook Layer (zero tokens)"
        HS["loop-safety.sh<br/>PreToolUse: block dangerous ops"]
        HB["backpressure-on-write.sh<br/>PostToolUse: lint + typecheck"]
        HC["auto-commit-on-green.sh<br/>PostToolUse: commit on green"]
    end

    subgraph "Skill Layer (on-demand)"
        SL["ralph-loop skill<br/>Iteration instructions"]
        SI["ralph-init skill<br/>Project initialization"]
        SS["ralph-status skill<br/>Progress reporting"]
    end

    subgraph "Outer Loop (external)"
        SDK["ralph-loop-controller.py<br/>Copilot SDK session loop"]
        GA[".github/workflows/ralph-loop.yml<br/>GitHub Actions CI trigger"]
    end

    subgraph "State Files"
        FP["fix_plan.md<br/>Task queue"]
        PM["PROMPT.md<br/>Stable task description"]
        ST[".ralph/state.json<br/>Iteration counter + bounds"]
        SP["specs/*.md<br/>Feature specifications"]
    end

    PL -->|invokes| RI
    PI -->|triggers| SI
    PS -->|triggers| SS

    RI -->|delegates to| RS
    RI -->|delegates to| TR
    RI -->|delegates to| QJ

    RP -->|handoff to| RI
    RI -->|handoff to| RR
    RR -->|handoff to| RP

    SDK -->|creates session, sends prompt| RI
    SDK -->|reads/writes| ST
    GA -->|triggers| SDK

    RI -->|reads| FP
    RI -->|reads| PM
    RI -->|reads| SP
    RI -->|mutates| FP

    CI -.->|loaded always| RI
    AM -.->|loaded always| RI
    SL -.->|loaded on match| RI

    HB -.->|triggers after writes| RI
    HC -.->|triggers after tests| RI
    HS -.->|triggers before shell| RI
```

---

## Known Limitations & Mitigations

| # | Limitation | Root Cause | Recommended Mitigation | Confidence |
|---|-----------|------------|------------------------|------------|
| 1 | **No Stop hook equivalent** — Copilot cannot intercept agent exit to create autonomous loops natively | Copilot hooks are event-level, not session-lifecycle-level with exit interception | Use Copilot SDK `createSession` → `sendAndWait` → loop in application code (Strategy A), or handoff chain for human-supervised loops (Strategy B) | **Medium** — SDK approach is viable but requires custom application |
| 2 | **Hook granularity is coarser** — Copilot hooks trigger on event types, not specific tool names with matchers | Architectural difference: Claude Code has tool-level matchers (`Write\|Edit\|MultiEdit`); Copilot has event categories | Hook scripts contain the same logic; only the trigger configuration differs. Test exact matcher syntax against your Copilot version. | **Low** — exact hook configuration format needs verification |
| 3 | **Sub-agents cannot invoke sub-agents** — single-level depth only | Both platforms enforce this constraint to prevent infinite recursion | Parent (RalphIterator) must invoke each sub-agent directly. No sub-agent chains. If a multi-step review pipeline is needed, the parent orchestrates each step. | **High** — documented constraint in both architectures |
| 4 | **No `disable-model-invocation` equivalent in Copilot skills** | Claude Code skills can be purely instructional (no LLM call). Copilot skills always involve LLM. | Accept that Copilot skills trigger LLM invocation. Minimize skill body size to control token cost. | **Medium** — minor token impact |
| 5 | **No `context: fork` or `agent: Explore` in Copilot skills** | Claude Code skill metadata fields not present in Copilot SKILL.md spec | Use sub-agents for context isolation instead. Status/read-only operations should use a sub-agent with read-only tools. | **High** — sub-agents provide equivalent isolation |
| 6 | **SDK session management is not declarative** | Claude Code's Stop hook is a shell script in config; Copilot's loop requires a Python/TypeScript application | Accept the trade-off. The SDK approach is more flexible (programmatic control) but less "configuration-as-code." Version-control the loop controller script. | **Medium** — trade-off is acceptable |
| 7 | **Copilot prompt files use `${input}` not `$ARGUMENTS`** | Different template variable syntax between platforms | Use `${input}` in `.prompt.md` files. Document the mapping for teams using both platforms. | **High** — simple syntax change |
| 8 | **No `permissionMode: bypassPermissions` in Copilot** | Copilot uses default-deny with Permission Handlers; no blanket bypass | Use SDK Permission Handler with explicit allowlist. For CI environments, the allowlist can be broader. | **High** — more secure by default |
| 9 | **Agent prompt 30K character limit** | Copilot `.agent.md` body has a hard limit | Keep agent prompts concise; move detailed instructions to skills (loaded on-demand) and reference files. | **High** — good practice regardless |
| 10 | **Plan file mutation by agent is non-deterministic** | LLM may incorrectly parse or update Markdown checkboxes | Add explicit instructions: "Mark ONLY the completed task. Do not reorder or reformat other tasks." Add a PostToolUse hook that validates fix_plan.md structure after writes. | **Medium** — prompt engineering + validation hook |

---

## Implementation Checklist

Ordered steps to implement from scratch. Each step references the specific files to create.

### Prerequisites
- [ ] GitHub Copilot enabled with agent mode access
- [ ] VS Code with Copilot extension (latest)
- [ ] Node.js / Python installed for hook scripts
- [ ] Git repository initialized

### Step 1: Global Conventions
- [ ] Create `.github/copilot-instructions.md` (Phase 0)
- [ ] Create `AGENTS.md` at project root (Phase 0)
- [ ] Verify both are loaded in Copilot chat (test with a simple question)

### Step 2: Plan and Specifications
- [ ] Create `PROMPT.md` with stable task description (Phase 1)
- [ ] Create `fix_plan.md` with prioritized task list (Phase 1)
- [ ] Create `specs/` directory with feature specs as needed (Phase 1)
- [ ] Create `.ralph/` directory for state tracking
- [ ] Initialize `.ralph/state.json` with bounds configuration

### Step 3: Sub-agents
- [ ] Create `.github/agents/researcher.agent.md` (Phase 2)
- [ ] Create `.github/agents/test-runner.agent.md` (Phase 2)
- [ ] Create `.github/agents/quality-judge.agent.md` (Phase 2)
- [ ] Test each sub-agent independently by invoking with @mention

### Step 4: Orchestrator Agent
- [ ] Create `.github/agents/ralph-iterator.agent.md` (Phase 3)
- [ ] Test: invoke @RalphIterator with a simple one-task fix_plan.md
- [ ] Verify sub-agent delegation works (Researcher, TestRunner)

### Step 5: Choose and Implement Loop Strategy

**Strategy A (Autonomous — SDK):**
- [ ] Create `tools/ralph-loop-controller.py` (Phase 5)
- [ ] Install Copilot SDK: `pip install copilot-sdk`
- [ ] Test with `max_iterations: 3` on a trivial project
- [ ] Create `.github/workflows/ralph-loop.yml` for CI (optional)

**Strategy B (Human-supervised — Handoffs):**
- [ ] Create `.github/agents/ralph-planner.agent.md` (Phase 4)
- [ ] Create `.github/agents/ralph-reviewer.agent.md` (Phase 4)
- [ ] Test handoff chain: Planner → Iterator → Reviewer → Planner

### Step 6: Hooks (Backpressure and Safety)
- [ ] Create `.github/hooks/loop-safety.sh` (Phase 7)
- [ ] Create `.github/hooks/backpressure-on-write.sh` (Phase 7)
- [ ] Create `.github/hooks/auto-commit-on-green.sh` (Phase 7)
- [ ] Make all hook scripts executable: `chmod +x .github/hooks/*.sh`
- [ ] Configure hooks in `.vscode/settings.json` (Phase 7)
- [ ] Test: write a file and verify lint/typecheck runs automatically

### Step 7: Skills and Prompt Files
- [ ] Create `.github/skills/ralph-loop/SKILL.md` (Phase 6)
- [ ] Create `.github/skills/ralph-init/SKILL.md` (Phase 6)
- [ ] Create `.github/skills/ralph-status/SKILL.md` (Phase 6)
- [ ] Create `.github/prompts/ralph-loop.prompt.md` (Phase 8)
- [ ] Create `.github/prompts/ralph-init.prompt.md` (Phase 8)
- [ ] Test: invoke `/ralph-init` and verify project structure is created

### Step 8: Integration Test
- [ ] Initialize a small project with `/ralph-init`
- [ ] Start one iteration with @RalphIterator or `/ralph-loop`
- [ ] Verify: plan read → search → implement → test → commit → plan update
- [ ] Run 3–5 iterations and verify iteration-over-iteration progress
- [ ] Verify completion promise terminates the loop (Strategy A) or final handoff (Strategy B)

### Step 9: Production Hardening
- [ ] Add `.ralph/` to `.gitignore` (except `state.json` if team visibility needed)
- [ ] Set appropriate `max_iterations` and `max_cost_usd` in state.json
- [ ] Add Docker/Dev Container configuration for sandboxed execution
- [ ] Add Slack/email notification on loop completion (via GitHub Actions)
- [ ] Document the workflow for your team

---

## Complete Project Structure

```
your-project/
├── .github/
│   ├── copilot-instructions.md              ← Global conventions (always-on)
│   ├── instructions/
│   │   ├── typescript.instructions.md       ← TS-specific rules (applyTo: "**/*.ts")
│   │   └── python.instructions.md           ← Python-specific rules
│   ├── agents/
│   │   ├── ralph-iterator.agent.md          ← Orchestrator (one loop iteration)
│   │   ├── ralph-planner.agent.md           ← Strategy B: handoff entry point
│   │   ├── ralph-reviewer.agent.md          ← Strategy B: review + gate
│   │   ├── researcher.agent.md              ← Sub-agent: read-only search
│   │   ├── test-runner.agent.md             ← Sub-agent: test + structured JSON
│   │   └── quality-judge.agent.md           ← Sub-agent: LLM-as-judge
│   ├── skills/
│   │   ├── ralph-loop/
│   │   │   └── SKILL.md                     ← Iteration instructions (on-demand)
│   │   ├── ralph-init/
│   │   │   └── SKILL.md                     ← Project initialization
│   │   └── ralph-status/
│   │       └── SKILL.md                     ← Progress reporting
│   ├── prompts/
│   │   ├── ralph-loop.prompt.md             ← /ralph-loop slash command
│   │   └── ralph-init.prompt.md             ← /ralph-init slash command
│   ├── hooks/
│   │   ├── loop-safety.sh                   ← PreToolUse: block dangerous ops
│   │   ├── backpressure-on-write.sh         ← PostToolUse: lint + typecheck
│   │   └── auto-commit-on-green.sh          ← PostToolUse: commit on green
│   └── workflows/
│       └── ralph-loop.yml                   ← GitHub Actions: CI-triggered loop
├── .vscode/
│   └── settings.json                        ← Hook configuration
├── tools/
│   └── ralph-loop-controller.py             ← Strategy A: SDK outer loop
├── AGENTS.md                                ← Agent operational procedures
├── PROMPT.md                                ← Stable task description
├── fix_plan.md                              ← Prioritized task queue
├── specs/                                   ← Feature specifications
│   └── *.md
├── .ralph/                                  ← Loop state (partially gitignored)
│   ├── state.json                           ← Iteration counter + bounds
│   ├── backpressure.log                     ← Lint/type failures per iteration
│   ├── completions.log                      ← Termination reasons
│   └── exit-report.md                       ← Final status on non-completion
└── src/                                     ← Source code
```

---

## Appendix: Cross-Platform Component Mapping

For teams operating in both Claude Code and GitHub Copilot environments, this table maps equivalent components across platforms.

| Concern | Claude Code Component | GitHub Copilot Component | Notes |
|---------|----------------------|--------------------------|-------|
| Global conventions | `CLAUDE.md` (project root) | `.github/copilot-instructions.md` | Both always-on; different file locations |
| Agent conventions | `AGENTS.md` | `AGENTS.md` | Same file, same location — cross-platform |
| Model-specific | `CLAUDE.md` | `CLAUDE.md` / `GEMINI.md` | Copilot auto-loads when model is active |
| Sub-agents | `.claude/agents/*.md` | `.github/agents/*.agent.md` | Different directories and extensions |
| Skills (on-demand) | `.claude/skills/*/SKILL.md` | `.github/skills/*/SKILL.md` | Same SKILL.md format (open standard) |
| Slash commands | `.claude/commands/*.md` | `.github/prompts/*.prompt.md` | Different naming; similar function |
| Hooks (deterministic) | `.claude/settings.json` hooks | `.vscode/settings.json` hooks | Different config format; same script logic |
| Loop engine | Stop hook (`exit 2` blocks exit) | SDK session controller / handoff chain | **Fundamental gap** — no direct equivalent |
| Permission model | `permissionMode` + hooks | `tools` whitelist + Permission Handler | Both least-privilege; different mechanisms |
| Sub-agent nesting | Single level only | Single level only | Same constraint on both platforms |
| Parallel sub-agents | Supported | Supported (experimental) | Both allow concurrent sub-agent execution |

---

## Appendix: Confidence Summary

| Decision | Confidence | Rationale |
|----------|------------|-----------|
| Instructions mapping (CLAUDE.md → copilot-instructions.md) | **High** | Identical loading semantics and purpose |
| Sub-agent mapping | **High** | Both platforms use the same isolated-context, single-level model |
| Skill mapping | **High** | SKILL.md is an open standard shared across both platforms |
| Handoff chain for human-supervised loops | **High** | Uses Copilot's native handoff mechanism as designed |
| SDK for autonomous outer loop | **Medium** | SDK API is documented but exact method signatures may vary |
| Hook configuration format | **Low** | Copilot hook JSON schema needs verification against current docs |
| PostToolUse matcher granularity | **Medium** | Copilot may use event types rather than tool-name matchers |
| GitHub Actions as outer loop trigger | **Medium** | Depends on Copilot SDK availability in CI environments |
| Plan file mutation reliability | **Medium** | LLM Markdown editing is non-deterministic; mitigated by validation hooks |

---

*Guide version: 1.0 · March 2026*
*Source documents: continuous-agent-loop-methodology.md, github-copilot-customization-architecture.md, workflow-patterns.md*
