# GitHub Copilot Customization Architecture
## Instructions · Skills · Custom Agents · Hooks · Plugins · SDK
### Best Practices for Engineers ｜ Principal Engineer Perspective
#### May 2026 (Revised)

---

## Table of Contents

1. [Architecture Overview — Six Core Components and Their Relationships](#chapter-1-architecture-overview)
2. [Instructions — Six File Types and the Layered Model](#chapter-2-instructions)
3. [Agent Skills — Progressive Disclosure and Token Management](#chapter-3-agent-skills)
4. [Custom Agents — Role Design, Handoffs, and Sub-agent Orchestration](#chapter-4-custom-agents)
5. [Agent Execution Environments — Local, CLI, Cloud, and Third-Party](#chapter-5-agent-execution-environments)
6. [Hooks — Lifecycle Interception, Backpressure, and Loop Control](#chapter-6-hooks)
7. [Agent Plugins — Packaged Distribution of Customizations](#chapter-7-agent-plugins)
8. [Where Does the Workflow Belong? — Common Anti-Patterns and Correct Placement](#chapter-8-where-does-the-workflow-belong)
9. [Complete Project Structure Example](#chapter-9-complete-project-structure-example)
10. [Token Cost Strategy](#chapter-10-token-cost-strategy)
11. [Security Best Practices](#chapter-11-security-best-practices)
12. [Appendix A — Copilot SDK Integration Patterns and Examples](#appendix-a-copilot-sdk-integration-patterns)

---

## Chapter 1: Architecture Overview

GitHub Copilot's customization system comprises **six core components**, each serving a distinct purpose within a layered, cooperative architecture. Understanding their relationships is a prerequisite for effective usage.

| Component | Analogy | Loading Behavior | Scope | Origin |
|-----------|---------|-----------------|-------|--------|
| **Instructions** | Company bylaws / employee handbook | Always-on or pattern-matched | Conventions, preferences, standards | GitHub + OpenAI + Anthropic |
| **Agent Skills** | Specialist training manuals | On-demand (description match or /invoke) | Complete workflows + scripts + examples | Anthropic (open standard) |
| **Custom Agents** | Dedicated roles (frontend engineer, security auditor) | User-selected / delegated by a parent agent | Persona + tool restrictions + handoffs + sub-agents + hooks | GitHub / VS Code |
| **Hooks** | Security checkpoints / automation triggers | Lifecycle event triggers (8 event types) | Permission checks, backpressure, loop control, notifications | GitHub / VS Code / Claude Code |
| **Agent Plugins** | Installable extension packs | Installed from marketplace or source | Bundles of agents + skills + hooks + MCP servers + commands | GitHub / VS Code / Claude Code |
| **Copilot SDK** | Programmatic remote control | Application invocation | Assembles all of the above into your own app | GitHub SDK |

> **Architectural Principle:** The foundation layer (Instructions) establishes *"who you are"*; the capability layer (Skills) provides *"how to do it"*; the role layer (Agents) defines *"who does it"*; the safety layer (Hooks) ensures *"it's done safely"*; and the distribution layer (Plugins) makes *"it all portable."*

---

## Chapter 2: Instructions

GitHub Copilot currently supports six distinct instruction mechanisms, each with different scopes, loading behaviors, and platform compatibility. [[REF-1]](#references) [[REF-3]](#references) [[REF-4]](#references)

### 2.1 Six Instruction Types

| Type | File Location | Loading Behavior | Supported Platforms | Purpose |
|------|--------------|-----------------|--------------------:|---------|
| **Repository-Wide** | `.github/copilot-instructions.md` | Always-on (injected every time) | VS Code, JetBrains, Eclipse, Xcode, GitHub.com | Global coding standards, tech stack preferences |
| **Path-Specific** | `.github/instructions/*.instructions.md` | File-matched via `applyTo` glob | VS Code, GitHub.com | Language- or framework-specific rules |
| **Agent Instructions** | `AGENTS.md` (any directory) | When a coding agent operates autonomously | VS Code, GitHub.com, Copilot CLI | Autonomous agent operational procedures |
| **Model-Specific** | `CLAUDE.md` / `GEMINI.md` | Always-on (when the corresponding model is active) | GitHub.com | Model-specific guidance |
| **Personal** | VS Code User Settings | Always-on (across workspaces) | VS Code | Individual preferences |
| **Organization** | GitHub Org settings | Always-on (organization-wide) | All platforms | Organization-level standards |

### 2.2 Precedence and Composition Rules

When multiple instruction types coexist, Copilot **merges them into the context**. Precedence from highest to lowest: [[REF-1]](#references)

```
Layer 0: Personal Instructions (VS Code Settings)         ← Highest precedence
Layer 1: copilot-instructions.md (repo-wide)               ← Always-on
Layer 2: *.instructions.md (matched by applyTo glob)       ← Conditionally loaded
Layer 3: AGENTS.md (when a coding agent is operating)      ← Agent-scoped
Layer 4: Skill (if the task matches a skill description)   ← On-demand
Layer 5: Custom Agent prompt (if a specific agent is selected) ← Explicitly selected
```

All applicable instructions are provided to Copilot simultaneously, so **avoid contradictions** between layers.

### 2.3 copilot-instructions.md Best Practices

- ✅ Keep it concise: **5–15 core rules** (200–500 tokens)
- ✅ Include only content that is relevant to *nearly every* interaction
- ❌ **Do not include workflow orchestration logic** (see Chapter 8)
- ❌ Do not duplicate content already covered by path-specific instructions
- ❌ Do not embed lengthy code examples (put those in Skills instead)

### 2.4 Key Difference: `applyTo: "*"` vs `copilot-instructions.md`

| Dimension | `copilot-instructions.md` | `.instructions.md` with `applyTo: "*"` |
|-----------|--------------------------|----------------------------------------|
| Trigger condition | **Unconditional** — included in every chat, agent run, and code review | **Conditional** — requires an active file context |
| Chat-only scenario | ✅ Injected | ❌ May not be injected (no file context) |
| `excludeAgent` support | ❌ Not available | ✅ Can exclude specific agents (e.g., `"code-review"`) |
| Platform support | JetBrains, Eclipse, Xcode, and all other platforms | VS Code and GitHub.com only |

**Practical guidance:**
- Rules that must apply **across all scenarios and all platforms** → `copilot-instructions.md`
- Rules that apply to all files but should **only affect the coding agent, not code review** → use `applyTo: "*"` with `excludeAgent`

### 2.5 Monorepo Discovery

VS Code discovers instructions, agents, skills, and hooks from **parent folders up to the repository root** when the `chat.useCustomizationsInParentRepositories` setting is enabled. This allows team-wide configurations to be shared across packages in a monorepo without duplication. [[REF-23]](#references)

---

## Chapter 3: Agent Skills

Agent Skills are an open standard (originally created by Anthropic) that works across VS Code, Copilot CLI, Copilot Coding Agent, and Claude Code. Their core design principle is **progressive disclosure**. [[REF-6]](#references) [[REF-7]](#references)

### 3.1 Three-Tier Loading Model

| Tier | Content | Token Budget | When Loaded |
|------|---------|-------------|-------------|
| **Tier 1: Metadata** | name + description (YAML frontmatter) | ~50–100 tokens/skill | **Always** (metadata for all skills is permanently in context) |
| **Tier 2: Body** | SKILL.md body content | Recommended < 500 tokens (hard limit: 5,000) | When Copilot determines relevance to the current task |
| **Tier 3: References** | Files under `references/` | Recommended < 1,000 tokens/file | When explicitly referenced by a skill instruction |

### 3.2 Skill Discovery Paths

Skills are auto-discovered from **multiple directories** (listed in priority order):

| Location | Scope | Platform |
|----------|-------|----------|
| `.github/skills/` | Repository-level | VS Code, Copilot CLI, GitHub.com |
| `.claude/skills/` | Repository-level (Claude Code compatibility) | VS Code, Copilot CLI |
| `.agents/skills/` | Repository-level (alternative convention) | VS Code, Copilot CLI |
| `~/.copilot/skills/` | User-level (personal skills across projects) | VS Code |
| `~/.github/skills/` | User-level (alternative) | VS Code |
| Plugin-bundled skills | Plugin-scoped | VS Code, Copilot CLI |

> **Cross-platform note:** The `.claude/skills/` path is supported for compatibility, allowing teams to share skill definitions between Claude Code and GitHub Copilot without duplication. [[REF-24]](#references)

### 3.3 Directory Structure

```
.github/skills/webapp-testing/
├── SKILL.md              # Required: primary instructions
├── LICENSE.txt            # Recommended: license terms
├── scripts/               # Optional: executable scripts
│   ├── helper.py
│   └── helper.ps1
├── references/            # Optional: on-demand documentation
│   ├── api_reference.md
│   └── workflow-setup.md
├── assets/                # Optional: static resources (images, templates, etc.)
│   └── baseline.png
└── templates/             # Optional: AI-modifiable scaffolds
    └── scaffold.py
```

### 3.4 SKILL.md Structure Example

```markdown
---
name: webapp-testing
description: >
  Toolkit for testing local web applications using Playwright.
  Use when asked to verify frontend functionality, debug UI behavior,
  capture browser screenshots, or check for visual regressions.
  Supports Chrome, Firefox, and WebKit browsers.
---

## Quick Start
1. Run `npx playwright install` to set up browsers
2. Execute test suite: `npx playwright test`

## Detailed Workflows
- For visual regression, see [references/visual-testing.md](./references/visual-testing.md)
- For debugging, see [references/debugging-guide.md](./references/debugging-guide.md)
```

> ⚠️ **Important:** The `description` field is the **sole criterion** Copilot uses to determine whether to load a skill. The more precise the description, the higher the true-positive rate and the lower the false-positive rate. Always describe both *what the skill does* and *when it should be triggered*.

---

## Chapter 4: Custom Agents

Custom Agents are specialized roles that shape Copilot into a particular "teammate." They are defined in `.agent.md` files stored under `.github/agents/` (repository-level) or `~/.github/agents/` (user-level, portable across projects). Understanding the two collaboration modes — **Handoff** and **Sub-agent** — is essential for designing effective multi-agent workflows. [[REF-8]](#references) [[REF-10]](#references)

### 4.1 Configuration Fields

| Frontmatter Field | Purpose | Example |
|--------------------|---------|---------|
| `name` | Display name | `Security Reviewer` |
| `description` | Role description (influences recommendation) | `Reviews code for security vulnerabilities` |
| `tools` | Allowed-tool whitelist | `['read', 'search', 'edit']` |
| `model` | Model selection (supports fallback lists) | `['Claude Opus 4.5', 'GPT-5.2']` |
| `handoffs` | Inter-agent transition configuration | See Section 4.2 |
| `agents` | Invocable sub-agent whitelist | `['Researcher', 'Implementer']` |
| `hooks` | Agent-scoped hooks (per-agent lifecycle automation) | See Section 4.8 |

### 4.2 Handoffs: User-Guided Agent Transitions

A handoff is a **built-in orchestration mechanism** in GitHub Copilot. When an agent completes its response, a handoff button appears in the UI. The user clicks it to switch to the target agent, carrying over the preset prompt and prior conversation context. [[REF-10]](#references)

**Key characteristic:** Handoffs are **user-driven** — each transition requires explicit human confirmation (unless `send: true` is set). This is a "relay race" model: the previous runner finishes and passes the baton to the next.

```yaml
# .github/agents/planner.agent.md
---
name: Planner
description: Generate implementation plans from requirements
tools: ['search', 'fetch']
handoffs:
  - label: Start Implementation        # Button label shown in the UI
    agent: Implementer                  # Target agent name
    prompt: "Implement the plan above." # Pre-filled prompt
    send: false                         # false = user must click to confirm
---

You are a planning specialist. For each feature request:
1. Research existing patterns in the codebase
2. Identify affected files and dependencies
3. Create a step-by-step implementation plan
4. List test cases that should be written
```

**Handoff workflow example: Planning → Implementation → Review**

```
User selects @Planner → Planner generates plan
    ↓ User clicks [Start Implementation] button
Implementer receives plan context → implements code
    ↓ User clicks [Review Code] button
Reviewer receives implementation → produces review report
    ↓ User clicks [Back to Planning] button (if revision is needed)
Planner receives review feedback → revises plan
```

### 4.3 Sub-agents: Programmatic Agent Delegation

A sub-agent is an entirely different collaboration mode. The parent agent **programmatically invokes** another agent as a subtask. The sub-agent runs in an **isolated context**, and upon completion, returns its results to the parent agent. This process is transparent to the user — no manual switching is required. [[REF-11]](#references) [[REF-12]](#references)

**Key characteristic:** Sub-agents are **agent-driven** — the parent agent autonomously decides when to invoke which sub-agent. This is a "delegation" model: a manager assigns tasks to reports, who deliver results upon completion.

To enable sub-agent invocation, the parent agent must:
1. Include `'agent'` in its `tools` list
2. Enumerate the allowed sub-agent names in the `agents` field

```yaml
# .github/agents/feature-builder.agent.md — Parent agent (orchestrator)
---
name: Feature Builder
description: Build features by researching first, then implementing
tools: ['agent']                         # Must include the 'agent' tool
agents: ['Researcher', 'Implementer']    # Whitelist: only these two may be invoked
---

You are a feature builder. For each task:
1. Use the Researcher agent to gather context and find relevant patterns
2. Create an implementation plan based on research findings
3. Use the Implementer agent to make the actual code changes
4. Review the results and iterate if needed
```

```yaml
# .github/agents/researcher.agent.md — Sub-agent (read-only research)
---
name: Researcher
description: Research codebase patterns and gather context
tools: ['codebase', 'fetch', 'usages']   # Read-only tools; no edit capability
---

Research thoroughly using read-only tools.
Return a summary of: relevant code patterns, file locations, and dependencies.
```

```yaml
# .github/agents/implementer.agent.md — Sub-agent (code implementation)
---
name: Implementer
description: Implement code changes based on provided context
tools: ['editFiles', 'terminalLastCommand']  # Write-capable tools
---

Implement changes based on the research and plan provided.
Follow project coding standards. Write tests for new functionality.
```

**Key constraints of sub-agents:** [[REF-11]](#references)
- ⚠️ **Sub-agents cannot invoke other sub-agents** (single-level depth only, preventing infinite recursion and privilege escalation)
- Sub-agents run in an isolated context — they do not see the parent agent's full conversation history, only the instructions passed to them
- Sub-agents can use **different models** — for example, the parent agent may use GPT-5.2 while the review sub-agent uses Claude Opus 4.5

### 4.4 Handoff vs Sub-agent: Core Comparison

These two mechanisms solve fundamentally different problems. Choosing the wrong one leads to unnatural workflows or reduced efficiency.

| Dimension | Handoff | Sub-agent |
|-----------|---------|-----------|
| **Trigger** | User clicks a button | Parent agent invokes programmatically |
| **Control** | User-driven (human-in-the-loop) | Agent-autonomous |
| **Context** | Shared conversation history (carries prior context) | Isolated context (clean new session) |
| **User experience** | Visible — user sees the agent switch | Transparent — user sees only the final result |
| **Depth limit** | Unlimited (users can switch back and forth) | Single level (sub-agents cannot invoke sub-agents) |
| **Model switching** | Each agent can specify a different model | Each sub-agent can specify a different model |
| **Best suited for** | Multi-stage pipelines requiring human review | Automated parallel/divide-and-conquer tasks |
| **Analogy** | Relay race (baton pass requires confirmation) | Task delegation (manager assigns work to reports) |

### 4.5 When to Use Handoffs vs Sub-agents

| Scenario | Recommended Mechanism | Rationale |
|----------|----------------------|-----------|
| Plan → Implement → Review pipeline | **Handoff** | Each stage's output requires human review before proceeding |
| Research + Implementation (auto-coordinated) | **Sub-agent** | Research is an auxiliary step that does not require user intervention |
| Automated code review feedback loop | **Sub-agent** | Parent writes code → sub-agent reviews → parent fixes → loop until pass |
| Parallel independent tasks (e.g., scanning separate modules) | **Sub-agent** | Isolated contexts prevent cross-contamination; results are aggregated |
| Cross-role collaboration requiring domain expertise | **Handoff** | User can provide feedback at each role's output stage |
| Concurrent security audit + performance testing | **Sub-agent** | Two independent tasks that can run in parallel; results are merged |

### 4.6 Advanced Pattern: Sub-agent Review Loop

One of the most powerful sub-agent applications is the **automated review loop** — the parent agent completes its work, invokes a review sub-agent to evaluate the results, and automatically iterates based on feedback, with no user intervention:

```yaml
# .github/agents/quality-coder.agent.md
---
name: Quality Coder
description: Write code with automatic quality review loop
tools: ['agent', 'editFiles', 'terminalLastCommand', 'search']
agents: ['CodeReviewer']
model: GPT-5.2
---

You are a quality-focused developer. For each coding task:
1. Implement the solution
2. Run the CodeReviewer agent to review your work
3. Read the review feedback carefully
4. Fix any issues the reviewer identified
5. Run the CodeReviewer again to verify fixes
6. Repeat until the reviewer gives a passing score (4/5 or higher)

Do NOT present the result to the user until the reviewer approves.
```

```yaml
# .github/agents/code-reviewer.agent.md
---
name: CodeReviewer
description: Review code for quality, security, and best practices
tools: ['codebase', 'search']     # Read-only — reviewers do not modify code
model: Claude Opus 4.5             # Deliberately uses a different model for review diversity
---

Review the provided code changes. Score on a 1-5 scale across:
- Security: No vulnerabilities, proper input validation
- Performance: No N+1 queries, efficient algorithms
- Maintainability: Clear naming, appropriate comments
- Test coverage: Key paths are tested

Return: overall score, list of issues, and suggested fixes.
```

> ⚠️ **Constraint reminder:** Because sub-agents cannot nest invocations, the CodeReviewer above cannot invoke further sub-agents. If your review pipeline requires multiple agent layers (e.g., CodeReviewer calling SecurityScanner), the top-level parent agent must invoke each one separately rather than having sub-agents call one another.

### 4.7 Cross-Reference: Claude Code Sub-agents

GitHub Copilot's sub-agent design draws inspiration from Claude Code, and the two systems have converged significantly since early 2026. Notable differences remain: [[REF-10]](#references) [[REF-22]](#references)

| Dimension | Claude Code Sub-agent | GitHub Copilot Sub-agent |
|-----------|----------------------|-------------------------|
| **Definition format** | Markdown + YAML frontmatter (in `~/.claude/agents/`) | `.agent.md` files (in `.github/agents/` or `~/.github/agents/`) |
| **Activation** | `/agents` command or manual file creation | Include `'agent'` in parent's `tools`; enumerate whitelist in `agents` |
| **Configurable fields** | prompt, tools, disallowedTools, model, permissionMode, mcpServers, hooks, maxTurns, skills, memory | name, description, tools, model, agents, handoffs, hooks |
| **Skill injection** | `skills` field injects skill content at startup | Indirect reference via `.agent.md` body |
| **Hook integration** | `PreToolUse` hooks can be defined within a sub-agent | Agent-scoped hooks in YAML frontmatter (preview) |
| **Permission model** | `bypassPermissions` can skip all permission checks | Three-level permissions: Default, Bypass Approvals, Autopilot |
| **Nesting limit** | Sub-agents cannot spawn sub-agents | Same constraint — single-level depth only |
| **Parallel execution** | Supported (multiple sub-agents can run concurrently in the background) | Supported |
| **User-level agents** | `~/.claude/agents/` | `~/.github/agents/` (portable across projects) |

### 4.8 Agent-Scoped Hooks

Custom agents can define hooks directly in their YAML frontmatter, allowing per-agent lifecycle automation without affecting other chat interactions. This is a preview feature controlled by the `chat.useCustomAgentHooks` setting. [[REF-23]](#references)

```yaml
# .github/agents/strict-formatter.agent.md
---
name: Strict Formatter
description: Agent that auto-formats code after every edit
hooks:
  PostToolUse:
    - type: command
      command: "./scripts/format-changed-files.sh"
---

You are a code editing agent. After making changes, files are automatically formatted.
```

When scoped to a custom agent, the `Stop` hook is also treated as `SubagentStop`, allowing the same hook to control both standalone and delegated execution. Agent-scoped hooks run **alongside** workspace-level and user-level hooks — they do not replace them.

---

## Chapter 5: Agent Execution Environments

Agents run in **four distinct environments**, each with different characteristics for autonomy, tooling access, and collaboration. Understanding these environments — and how to hand off between them — is essential for modern multi-agent workflows. [[REF-25]](#references)

### 5.1 Four Environment Types

| Environment | Where It Runs | Interaction Model | Best For |
|------------|--------------|-------------------|----------|
| **Local** | VS Code agent loop | Interactive, in-editor | Exploratory tasks, rapid iteration, full workspace access |
| **Copilot CLI** | Background on your machine | Autonomous (optional Git worktree isolation) | Long-running tasks, parallel sessions, hands-off implementation |
| **Cloud** | GitHub remote infrastructure | Asynchronous, PR-integrated | Team collaboration, CI/CD-triggered tasks, issue-to-PR workflows |
| **Third-party** | Anthropic (Claude Code) or OpenAI agent harnesses | Provider-specific | Using specialized agent runtimes with their native tooling |

### 5.2 Autonomy Levels (Permission Modes)

All local and Copilot CLI sessions support three permission levels, configurable per session or as a persistent default via `chat.permissions.default`: [[REF-23]](#references)

| Permission Level | Behavior | Use Case |
|-----------------|----------|----------|
| **Default Approvals** | Agent asks before running terminal commands and file writes | Maximum oversight; recommended for unfamiliar codebases |
| **Bypass Approvals** | Agent auto-approves safe actions, asks for risky ones | Balanced autonomy; good for routine development |
| **Autopilot** (Preview) | Agent approves everything, auto-retries on errors, works until task completion | Fully autonomous; ideal for well-scoped tasks on feature branches |

> ⚠️ **Autopilot caution:** Autopilot mode is in public preview (April 2026+). The agent continues autonomously until it calls the `task_complete` tool. Always use on feature branches, not directly on main. Review the diff before merging — fully autonomous does not mean infallible. [[REF-26]](#references)

### 5.3 Cross-Environment Handoffs

Tasks can be handed off between environments to take advantage of each one's strengths:

```
Plan locally → Hand off to CLI for autonomous implementation → Delegate to Cloud for PR creation
```

| Handoff Direction | Mechanism | Context Transfer |
|-------------------|-----------|-----------------|
| Local → Copilot CLI | Select "Copilot CLI" from the session target dropdown | Full conversation history and context carried over |
| Local → Cloud | Select "Cloud" from the agent picker | Creates GitHub issue and PR on remote infrastructure |
| Copilot CLI → Cloud | `/delegate` command | Additional instructions can be appended |
| Copilot CLI → Remote | `/remote on` command | Session controllable from github.com or GitHub Mobile |

> **Plan + Autopilot pattern:** Use the Plan agent locally to create an implementation plan, then hand off to Copilot CLI in Autopilot mode for autonomous execution. This combines human oversight during planning with autonomous execution during implementation. [[REF-27]](#references)

### 5.4 Built-in Specialized Agents

Copilot CLI includes built-in agents that are automatically delegated to when appropriate:

| Agent | Purpose | Auto-Delegation Trigger |
|-------|---------|------------------------|
| **Explore** | Fast codebase analysis and targeted queries | Questions about code structure, finding patterns |
| **Task** | Running builds and tests | Build/test/lint requests |
| **Code Review** | High-signal change review | Review-related prompts |
| **Plan** | Implementation planning | Complex multi-step task planning |

Multiple built-in agents can run in parallel. Background delegation is supported via the `&` prefix (e.g., `& implement the auth module`), freeing the terminal for other work. Use `/resume` to switch between local and remote sessions. [[REF-28]](#references)

---

## Chapter 6: Hooks

Hooks are **deterministic code** that executes at specific points in the agent execution lifecycle. Unlike Instructions, Skills, and Agents, hooks are **not prompts for the LLM** — they are scripts that run unconditionally when their trigger event fires. [[REF-15]](#references) [[REF-17]](#references) [[REF-29]](#references)

### 6.1 Eight Hook Event Types

VS Code, Copilot CLI, and the Cloud coding agent share a unified hook model with **eight lifecycle events**:

| Hook Event | Trigger | Can Block? | Typical Use Cases |
|-----------|---------|-----------|-------------------|
| `SessionStart` | Agent session begins or resumes | No (observational) | Environment initialization, context loading, session logging |
| `UserPromptSubmit` | User submits a prompt | No (observational) | Audit logging, prompt analysis, usage tracking |
| `PreToolUse` | Before any tool invocation (bash, edit, view, etc.) | ✅ **Yes** — can approve, deny, or ask | Permission checks, parameter validation, blocking dangerous operations |
| `PostToolUse` | After a tool invocation completes | ✅ **Yes** — can block further processing | Lint/format, logging, backpressure, test-on-write |
| `PreCompact` | Before conversation context is compacted | No (observational) | Export important context, save state before truncation |
| `SubagentStart` | A sub-agent is spawned | No (inject context) | Track sub-agent usage, inject project guidelines into sub-agent context |
| `SubagentStop` | A sub-agent completes | ✅ **Yes** — can block sub-agent from stopping | Aggregate results, force sub-agent to continue, cleanup |
| `Stop` | Agent session ends | ✅ **Yes** — can block agent from stopping | **Loop control**, generate reports, cleanup, send notifications |

### 6.2 Hook Configuration

Hooks are configured in JSON files at multiple levels:

| Level | Location | Scope |
|-------|----------|-------|
| **Workspace** | `.github/hooks/*.json` (cloud agent), `.vscode/hooks.json`, or `hooks.json` in repo root | Repository-specific |
| **User** | `~/.vscode/hooks.json` or equivalent user config directory | All workspaces |
| **Agent-scoped** | YAML frontmatter in `.agent.md` files | Per-agent |
| **Plugin-bundled** | `hooks.json` within plugin package | Plugin-scoped |

Workspace hooks take precedence over user hooks for the same event type. When multiple hooks target the same event, all execute. For `PreToolUse`, the **most restrictive** permission decision wins: `deny` > `ask` > `allow`.

**Basic configuration example:**

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "type": "command",
        "command": "./scripts/security-check.sh",
        "timeout": 15
      }
    ],
    "PostToolUse": [
      {
        "type": "command",
        "command": "./scripts/format.sh",
        "windows": "powershell -File scripts\\format.ps1",
        "linux": "./scripts/format-linux.sh",
        "osx": "./scripts/format-mac.sh"
      }
    ],
    "Stop": [
      {
        "type": "command",
        "command": "./scripts/session-report.sh"
      }
    ]
  }
}
```

### 6.3 Hook Communication Protocol

Hooks communicate with the agent runtime through **stdin** (JSON input) and **stdout** (JSON output).

**Common input fields (received by every hook):**

```json
{
  "timestamp": "2026-02-09T10:30:00.000Z",
  "cwd": "/path/to/workspace",
  "sessionId": "session-identifier",
  "hookEventName": "PreToolUse",
  "transcript_path": "/path/to/transcript.json"
}
```

**Common output fields (returned via stdout):**

```json
{
  "continue": true,
  "stopReason": "Security policy violation",
  "systemMessage": "Unit tests failed"
}
```

**Exit code behavior:**

| Exit Code | Effect |
|-----------|--------|
| `0` | Success — hook completed normally |
| `1` | Error — hook failed (agent continues; error logged) |
| `2` | **Block** — the operation is prevented; stderr is shown to the model as context |

### 6.4 Hook-Specific Output Patterns

#### PreToolUse — Permission Decisions

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "Command 'rm -rf /' is blocked by security policy"
  }
}
```

Permission values: `allow` | `ask` (prompt user) | `deny`

#### PostToolUse — Block Further Processing

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "decision": "block"
  }
}
```

#### Stop — Prevent Agent from Stopping (Loop Control)

```json
{
  "hookSpecificOutput": {
    "hookEventName": "Stop",
    "decision": "block",
    "reason": "Run the test suite before finishing"
  }
}
```

> ⚠️ **Loop safety:** When a Stop hook blocks the agent from stopping, the agent continues running and additional turns consume premium requests. Always check the `stop_hook_active` field in the Stop hook input to prevent the agent from running indefinitely.

#### SubagentStart — Inject Context

```json
{
  "hookSpecificOutput": {
    "hookEventName": "SubagentStart",
    "additionalContext": "This subagent should follow the project coding guidelines"
  }
}
```

#### SubagentStop — Force Sub-agent to Continue

```json
{
  "hookSpecificOutput": {
    "hookEventName": "SubagentStop",
    "decision": "block",
    "reason": "Verify subagent results before completing"
  }
}
```

### 6.5 Practical Hook Examples

#### Auto-Format After Every Edit

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "type": "command",
        "command": "npx prettier --write \"$TOOL_INPUT_FILE_PATH\""
      }
    ]
  }
}
```

#### Security Gate — Block Dangerous Commands

```bash
#!/bin/bash
# scripts/security-check.sh — PreToolUse hook
INPUT=$(cat)
TOOL_NAME=$(echo "$INPUT" | jq -r '.toolName')
COMMAND=$(echo "$INPUT" | jq -r '.toolInput.command // ""')

if [ "$TOOL_NAME" = "bash" ]; then
  if echo "$COMMAND" | grep -qE 'rm\s+-rf\s+/|sudo\s+rm|git push.*--force'; then
    echo '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"Dangerous command blocked"}}' 
    exit 0
  fi
fi

echo '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow"}}'
exit 0
```

#### Autonomous Loop — Stop Hook as Loop Controller

The Stop hook's ability to block agent exit makes it the **native mechanism for implementing continuous agent loops** in both VS Code and Copilot CLI — directly equivalent to Claude Code's Stop hook:

```bash
#!/bin/bash
# scripts/loop-controller.sh — Stop hook that implements a continuous loop
INPUT=$(cat)
STOP_HOOK_ACTIVE=$(echo "$INPUT" | jq -r '.stop_hook_active // false')

# Prevent infinite loops
if [ "$STOP_HOOK_ACTIVE" = "true" ]; then
  exit 0  # Allow exit — already continuing from a previous Stop hook
fi

STATE_FILE=".loop/state.json"
if [ ! -f "$STATE_FILE" ]; then
  exit 0  # No loop state — allow normal exit
fi

ITERATION=$(jq -r '.iteration' "$STATE_FILE")
MAX_ITER=$(jq -r '.max_iterations' "$STATE_FILE")

# Increment iteration
NEW_ITER=$((ITERATION + 1))
jq --argjson i "$NEW_ITER" '.iteration = $i' "$STATE_FILE" > tmp.json && mv tmp.json "$STATE_FILE"

# Check bounds
if [ "$NEW_ITER" -ge "$MAX_ITER" ]; then
  echo '{"systemMessage":"Loop complete: max iterations reached"}' 
  exit 0
fi

# Check for completion promise in transcript
TRANSCRIPT=$(cat "$(echo "$INPUT" | jq -r '.transcript_path')" 2>/dev/null || echo "")
if echo "$TRANSCRIPT" | grep -qF '<promise>COMPLETE</promise>'; then
  echo '{"systemMessage":"Loop complete: all tasks finished"}'
  exit 0
fi

# Block exit — continue the loop
echo '{"hookSpecificOutput":{"hookEventName":"Stop","decision":"block","reason":"Continue to next task in fix_plan.md. Read the plan and implement the next incomplete item."}}'
exit 0
```

### 6.6 Claude Code vs GitHub Copilot Hook Comparison (Updated)

The two hook systems have **converged significantly** since early 2026. The primary differences are now syntactic rather than architectural:

| Dimension | Claude Code | GitHub Copilot (VS Code / CLI / Cloud) |
|-----------|------------|----------------------------------------|
| **Event types** | PreToolUse, PostToolUse, Stop, SubagentStop, SubagentStart, PreCompact | SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PreCompact, SubagentStart, SubagentStop, Stop |
| **Granularity** | Tool-level (`matcher` field filters by tool name) | Tool-level (VS Code parses `matcher` for compatibility but currently ignores values; filter in script) |
| **Configuration** | `.claude/settings.json` or agent YAML frontmatter | `.github/hooks/*.json`, `hooks.json`, or agent YAML frontmatter |
| **Blocking mechanism** | Exit code 2 = block the operation | Exit code 2 = block; also JSON `decision: "block"` or `permissionDecision: "deny"` |
| **Loop control** | Stop hook exit code 2 re-injects prompt | Stop hook `decision: "block"` with `reason` continues the agent |
| **Per-agent hooks** | `hooks` field in sub-agent YAML | `hooks` field in `.agent.md` YAML frontmatter (preview) |
| **Plugin hooks** | Claude Code plugin format (`hooks/hooks.json`) | Copilot format (`hooks.json` at root) or Claude format (auto-detected) |
| **Cross-tool compatibility** | — | VS Code parses Claude Code hook configs; converts camelCase ↔ PascalCase |

> **Key convergence:** The claim in the February 2026 edition that Copilot hooks are "event-level" while Claude Code hooks are "tool-level" is **no longer accurate**. Both systems support `PreToolUse` and `PostToolUse` at the same tool-level granularity, use `exit 2` for blocking, and support Stop hooks that can prevent session termination.

> **ℹ️ Token impact:** Hooks execute at the code level and bypass the LLM entirely, so they **consume zero tokens**. This is their fundamental distinction from Instructions and Skills. However, when a Stop hook blocks exit, the additional agent turns that follow **do consume premium requests**.

---

## Chapter 7: Agent Plugins

Agent Plugins are **prepackaged bundles of customizations** that can be discovered, installed, and managed from plugin marketplaces. A single plugin can provide any combination of slash commands, agent skills, custom agents, hooks, and MCP servers. Plugins work alongside locally defined customizations. [[REF-30]](#references)

### 7.1 What a Plugin Can Bundle

| Component | Plugin Location | Notes |
|-----------|----------------|-------|
| Slash commands | `commands/` directory | User-invocable via `/command` |
| Agent skills | `skills/` directory | Auto-discovered when relevant |
| Custom agents | `agents/` directory | Appear in the agent picker |
| Hooks | `hooks.json` (Copilot format) or `hooks/hooks.json` (Claude format) | Run alongside workspace/user hooks |
| MCP servers | `.mcp.json` at plugin root | Start/stop with plugin enable/disable |

### 7.2 Plugin Formats

The plugin system supports **two formats**, and VS Code auto-detects which is in use:

| Format | Manifest | Root Token | Hook Location | Origin |
|--------|----------|-----------|---------------|--------|
| **Copilot** | `plugin.json` at root | N/A | `hooks.json` at root | GitHub |
| **Claude** | `.claude/plugin.json` | `${CLAUDE_PLUGIN_ROOT}` | `hooks/hooks.json` | Anthropic |

Both formats are shared across VS Code, Copilot CLI, and Claude Code. A single plugin repository can work across all three tools.

**Copilot-format `plugin.json` example:**

```json
{
  "name": "my-dev-tools",
  "description": "React development utilities",
  "version": "1.2.0",
  "author": { "name": "Jane Doe" },
  "skills": "skills/",
  "agents": "agents/",
  "hooks": "hooks.json",
  "mcpServers": ".mcp.json"
}
```

### 7.3 Plugin Discovery and Installation

| Method | Command / Action |
|--------|-----------------|
| **Marketplace browsing** | VS Code: Agent Customizations editor → Plugins tab |
| **CLI install** | `copilot plugin install <plugin-name>@<marketplace>` |
| **Install from source** | VS Code: Command Palette → "Chat: Install Plugin From Source" → enter Git URL |
| **Add marketplace** | `chat.plugins.marketplaces` setting (user-level only) |

Default marketplaces: `github/copilot-plugins` and `github/awesome-copilot`.

Marketplace references support: shorthand (`owner/repo`), HTTPS git URL, SCP-style git URL, and `file:///` paths. Private repositories are supported via SSH or token auth.

### 7.4 Enterprise-Managed Plugins

As of May 2026, GitHub enterprise administrators can **distribute CLI plugins as a managed standard** — centralizing the distribution of Skills, Hooks, and MCP server configurations that were previously personal or repository-level. [[REF-31]](#references)

Key enterprise capabilities:
- Required plugins (e.g., a security Hook that must be active for all users)
- Optional plugins (e.g., framework-specific skills that teams can choose)
- MCP server allowlists enforced at the organization level
- Centralized version management and rollback

This separates **distribution** (what's available) from **choice** (what individuals activate), preventing configuration drift across large organizations.

### 7.5 Plugin Lifecycle

| State | Behavior |
|-------|----------|
| **Installed** | Skills, agents, hooks, MCP servers, and commands are active |
| **Disabled** | All components become unavailable; dimmed in UI |
| **Uninstalled** | Removed from disk (external sources) or deactivated (marketplace-inlined) |

Plugin hooks run alongside workspace and user hooks. For `PreToolUse`, the most restrictive permission across all hooks wins.

---

## Chapter 8: Where Does the Workflow Belong?

**This is the most common architectural anti-pattern in the community.** Many engineers define workflows and agent dispatch logic inside `copilot-instructions.md`. This is not a best practice.

### 8.1 Why Workflows Do Not Belong in copilot-instructions.md

1. **Token waste:** `copilot-instructions.md` is always-on. When a user asks a simple question, the workflow content still occupies the context window.

2. **Separation-of-concerns violation:** Instructions are *standards*, not *runbooks*. Complex orchestration logic should not be intermixed with code style rules. A useful mental model: Instructions = the agent's "personality"; Prompts = the specific tasks you want it to perform.

3. **Unreliable execution:** The non-deterministic nature of LLMs means that the more complex the procedural instruction, the more likely the agent is to deviate. Handoffs and hooks, by contrast, are deterministic mechanisms.

### 8.2 Correct Placement Reference

| Workflow Type | Correct Location | Rationale |
|--------------|-----------------|-----------|
| Simple linear operational flows (build → test → lint) | `AGENTS.md` | Operational guidance for autonomous coding agents |
| Multi-stage pipelines requiring human review (Plan → Implement → Review) | `.agent.md` + `handoffs` | Handoffs are a deterministic UI mechanism with human gating at each stage |
| Automated divide-and-conquer / parallel tasks (Research + Implement) | `.agent.md` + `agents` (sub-agent) | Parent agent delegates programmatically; no user intervention required |
| Task-specific detailed procedures (e.g., debugging CI) | `SKILL.md` | Loaded on-demand; does not consume tokens in unrelated scenarios |
| User-triggered repeatable tasks | `.prompt.md` | Explicitly invoked (/command); not always-on |
| Deterministic enforcement (lint, format, security gates) | Hooks (`.github/hooks/*.json`) | Zero tokens; unconditional execution |
| Autonomous loop control (continue until done) | Stop hook | Deterministic loop engine; blocks exit until conditions met |
| Portable, shareable workflow packages | Agent Plugin (`plugin.json`) | Distributable bundle of agents + skills + hooks + MCP |
| Global coding standards | `copilot-instructions.md` | **The only content that should be always-on** |

### 8.3 Layered Model Overview

```
┌──────────────────────────────────────────────────────────────┐
│  copilot-instructions.md                                      │
│  ✅ Coding standards, naming conventions, tech stack prefs     │
│  ✅ "Use TypeScript strict mode"                               │
│  ✅ "Prefer pnpm over npm"                                     │
│  ❌ Do NOT include workflow orchestration logic                 │
│  ❌ Do NOT include "when X happens, call agent Y"              │
├──────────────────────────────────────────────────────────────┤
│  AGENTS.md                                                    │
│  ✅ Build/test/deploy steps for autonomous agent operation     │
│  ✅ "Run tests before committing"                              │
│  ✅ Simple linear operational procedures                       │
├──────────────────────────────────────────────────────────────┤
│  .agent.md (Custom Agents)                                    │
│  ✅ Handoff: multi-stage pipelines with human review           │
│  ✅ Sub-agent: automated divide-and-conquer / review loops     │
│  ✅ "Research → Plan → Implement → Review" orchestration       │
├──────────────────────────────────────────────────────────────┤
│  Hooks (.github/hooks/*.json)                                 │
│  ✅ Deterministic enforcement: lint, format, security gates    │
│  ✅ Loop control via Stop hook                                 │
│  ✅ Sub-agent context injection via SubagentStart              │
├──────────────────────────────────────────────────────────────┤
│  SKILL.md (Agent Skills)                                      │
│  ✅ Task-specific detailed steps + scripts                     │
│  ✅ "How to debug CI", "How to run DB migrations"              │
├──────────────────────────────────────────────────────────────┤
│  .prompt.md (Prompt Files)                                    │
│  ✅ User-triggered task workflows via /command                 │
│  ✅ "/plan-feature", "/generate-endpoint"                      │
├──────────────────────────────────────────────────────────────┤
│  Plugin (plugin.json)                                         │
│  ✅ Portable bundles of agents + skills + hooks + MCP          │
│  ✅ Distributable via marketplace or Git source                │
└──────────────────────────────────────────────────────────────┘
```

> **General rule:** If the content is needed in *nearly every interaction* → Instructions. If it is needed *only for specific tasks* → Skill or Prompt. If it involves *inter-agent collaboration* → `.agent.md`, choosing Handoff (human review required) or Sub-agent (fully automated) accordingly. If it must execute unconditionally and deterministically → Hook. If it should be portable and shareable → Plugin.

---

## Chapter 9: Complete Project Structure Example

Below is the recommended directory structure for a full-stack project (TypeScript frontend, Python backend, GitHub Actions CI/CD):

```
your-project/
├── .github/
│   ├── copilot-instructions.md          ← Layer 1: Global standards (5–15 rules)
│   ├── instructions/
│   │   ├── typescript.instructions.md   ← Layer 2: TS file rules (applyTo: "**/*.ts")
│   │   ├── python.instructions.md       ← Layer 2: Python file rules (applyTo: "**/*.py")
│   │   └── security.instructions.md     ← Layer 2: Security-related files
│   ├── agents/
│   │   ├── planner.agent.md             ← Planning role (handoff → Implementer)
│   │   ├── implementer.agent.md         ← Implementation role (handoff → Reviewer)
│   │   └── reviewer.agent.md            ← Review role
│   ├── skills/
│   │   ├── ci-debugging/
│   │   │   ├── SKILL.md                 ← CI debugging skill
│   │   │   └── references/
│   │   │       └── common-errors.md
│   │   └── db-migration/
│   │       ├── SKILL.md                 ← DB migration skill
│   │       └── scripts/
│   │           └── generate-migration.sh
│   ├── hooks/
│   │   ├── security.json                ← PreToolUse: block dangerous commands
│   │   └── formatting.json              ← PostToolUse: auto-format on write
│   └── prompts/
│       ├── plan-feature.prompt.md       ← /plan-feature slash command
│       └── generate-endpoint.prompt.md  ← /generate-endpoint
├── AGENTS.md                            ← Layer 3: Agent operational procedures
├── CLAUDE.md                            ← Claude-specific guidance
└── src/
```

### File Content Examples

**`.github/copilot-instructions.md`** — Concise, global, always-on:

```markdown
# Project Standards
- Use TypeScript strict mode for all .ts/.tsx files
- Use Python 3.12+ with type hints for all .py files
- Prefer pnpm over npm for package management
- All API endpoints must include OpenAPI annotations
- Write unit tests for every new function (pytest / vitest)
- Follow conventional commits format
- Never commit secrets or API keys
```

**`AGENTS.md`** — Coding agent operational guidance:

```markdown
# Build & Test
- Frontend: `pnpm install && pnpm build && pnpm test`
- Backend: `pip install -e . && pytest`
- Lint: `pnpm lint:fix && ruff check --fix`

# Before Committing
1. Run all tests and ensure they pass
2. Run lint and fix any issues
3. Use conventional commit format
```

**`.github/hooks/security.json`** — Deterministic security enforcement:

```json
{
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "./scripts/security-check.sh",
        "timeoutSec": 15
      }
    ]
  }
}
```

---

## Chapter 10: Token Cost Strategy

Understanding each component's token consumption pattern is critical to sound architectural decisions.

### 10.1 Token Consumption by Component

| Component | Loading Mechanism | Token Cost per Invocation | Optimization Guidance |
|-----------|------------------|--------------------------|----------------------|
| `copilot-instructions.md` | Always-on | 200–500 tokens (recommended) | Limit to 5–15 rules |
| Path-specific `.instructions.md` | Conditional (glob match) | 100–300 tokens/file | Split by language/framework |
| `AGENTS.md` | During agent operation | 200–500 tokens | Focus on build/test commands |
| Skill metadata | Always-on | ~50–100 tokens/skill | Write precise descriptions |
| Skill body | On-demand | < 500 tokens (recommended) | Move detailed content to `references/` |
| Skill references | On-demand | < 1,000 tokens/file | Split into small files |
| Custom Agent prompt | Always-on once selected | 30,000 character limit | Shorter is better |
| Sub-agent invocation | On-demand (when parent delegates) | Isolated context; does not accumulate parent history | Split research vs implementation; keep each concise |
| **Hooks** | **Event-triggered** | **0 tokens (code-level execution)** | **No limit — but Stop hook continuations consume premium requests** |
| Plugin components | Same as their individual types | Same as their individual types | Disabling a plugin disables all its token-consuming components |

### 10.2 Cost Spectrum

```
Low cost ──────────────────────────────────────────── High cost

  Hooks        Path-Specific     Repo-Wide       Skills        Agent Prompt
  (0 tokens)   Instructions     Instructions    (on-demand)    (always-on
               (conditional)    (always-on)     (loaded on      when selected)
                                                 match)
```

### 10.3 Strategic Principles

| Principle | Explanation |
|-----------|-------------|
| **Never always-on what can be loaded on-demand** | Skill > Instructions (for non-essential detailed guidance) |
| **Never use Instructions when Hooks (zero tokens) suffice** | Example: "Lint before every commit" → use a PostToolUse Hook, not an Instruction |
| **Never put in Instructions what belongs in a Skill (on-demand)** | Task-specific detailed procedures belong in Skills |
| **Write precise Skill metadata** | Description quality directly affects both trigger accuracy and token efficiency |
| **Keep global Instructions stable** | Avoid frequent changes that invalidate caching |
| **Use SubagentStart hooks to inject context instead of Instructions** | Inject project conventions into sub-agents via hooks rather than duplicating in Instructions |
| **Disable unused plugins** | Each enabled plugin contributes its skills, agents, and MCP tool descriptions to the token budget |

---

## Chapter 11: Security Best Practices

| Layer | Risk | Mitigation |
|-------|------|------------|
| **Instructions** | Prompt injection: malicious content may be injected into instruction files | Version control + code review for all instruction changes |
| **Skills** | Third-party skills may contain malicious scripts | Audit all shared skills before use; test in sandboxed environments |
| **Custom Agents** | Over-permissioning: overly broad tool whitelists | **Principle of least privilege**: grant only the necessary tools |
| **Hooks** | Malicious hook scripts; hooks receive agent input | Audit hook scripts; validate and sanitize all input; use simple, deterministic logic |
| **Plugins** | Untrusted plugins execute hooks and MCP servers locally | Review plugin contents and publisher before installing; disable untrusted plugins |
| **SDK** | Privilege escalation: default tools may be too powerful | Use **Permission Handlers** to explicitly approve each dangerous operation |
| **Autopilot** | Fully autonomous execution without human review | Use only on feature branches; review diffs before merging; set max continuation limits |
| **Organization** | Inconsistent standards, uncontrolled permissions | Organization-level Instructions + MCP allowlists + enterprise-managed plugins |

### Security Design Principles

1. **Default deny:** In the SDK, agents cannot execute shell commands, read/write files, or fetch URLs by default. Developers must explicitly approve operations via Permission Handlers.

2. **Least privilege:** A custom agent's `tools` field should list only the tools required for its role. Reviewers do not need `edit`; planners do not need `shell`.

3. **Permission escalation ladder:** Start with Default Approvals. Use Bypass Approvals for routine tasks. Reserve Autopilot for well-scoped work on feature branches with tested codebases.

4. **Container isolation:** Agents with shell or file permissions should run inside Docker containers or Dev Containers. VS Code supports sandboxed MCP servers (`chat.mcp.sandbox`) to limit file and network access on macOS and Linux.

5. **Audit trail:** Use `PreToolUse`, `PostToolUse`, and `SessionStart` hooks to log all tool invocations for post-hoc auditing.

6. **Enterprise governance:** Use MCP server allowlists (configurable at the GitHub organization level) and enterprise-managed plugins to enforce baseline security policies across all developers.

7. **Hook security:** Hooks execute with the same permissions as VS Code / the CLI. Never hardcode secrets in hook scripts. Validate and sanitize all JSON input received from the agent.

---

## Appendix A: Copilot SDK Integration Patterns

The Copilot SDK wraps the Copilot CLI's agent runtime as a programmatically invocable library. It is currently in **public preview** and available for **Node.js, Python, Go, .NET, and Java**. The CLI is bundled automatically for Node.js, Python, and .NET — no separate installation is required. [[REF-32]](#references)

### A.1 Architecture Overview

The SDK communicates with Copilot CLI (server mode) via JSON-RPC. Your application calls CLI capabilities through the SDK client:

```
Your Application  →  SDK Client  →  JSON-RPC  →  Copilot CLI (Server Mode)
                     |                           |
                     |— Custom Tools              |— Built-in Tools (fs/git/shell)
                     |— Permission Handler        |— MCP Servers
                     |— Custom Agents             |— Skills (auto-discovered)
                     |— Event Listeners           |— AGENTS.md (auto-discovered)
                     └— Instructions              └— Hooks (auto-discovered)
```

The SDK automatically manages the CLI process lifecycle. Supported runtimes: **Node.js, Python, Go, .NET, and Java**.

### A.2 Installation

```bash
# Node.js / TypeScript
npm install @github/copilot-sdk

# Python
pip install github-copilot-sdk

# Go
go get github.com/github/copilot-sdk/go

# .NET
dotnet add package GitHub.Copilot.SDK

# Java (Maven)
<dependency>
  <groupId>com.github</groupId>
  <artifactId>copilot-sdk-java</artifactId>
  <version>${copilot.sdk.version}</version>
</dependency>
```

### A.3 BYOK (Bring Your Own Key)

The SDK supports using your own API keys from supported LLM providers (OpenAI, Azure AI Foundry, Anthropic) instead of or alongside the Copilot-hosted models. This uses key-based authentication only — Microsoft Entra ID and managed identities are not supported. [[REF-32]](#references)

---

### A.4 Three Approaches for Injecting Instructions via the SDK

| Approach | Code Example | Use Case |
|----------|-------------|----------|
| **Session parameter** | `session = createSession({ instructions: "..." })` | Programmatic control, no file dependency |
| **Filesystem auto-discovery** | CLI auto-scans `copilot-instructions.md`, `AGENTS.md` | Projects with existing repo-level configuration |
| **Environment variable** | `COPILOT_CUSTOM_INSTRUCTIONS_DIRS=dir1,dir2` | Shared instructions across multiple projects |

#### Example: Session-Level Injection

```typescript
const session = await client.createSession({
    model: "claude-sonnet-4.5",
    instructions: `You are a code analysis specialist.
Follow these standards:
- Use TypeScript strict mode
- All functions must have JSDoc comments
- Prefer functional programming patterns`,
});
```

#### Example: Filesystem Auto-Discovery

```python
# The SDK delegates to Copilot CLI under the hood.
# The CLI automatically scans the working directory for:
#   - .github/copilot-instructions.md
#   - AGENTS.md
#   - .github/instructions/*.instructions.md
#   - CLAUDE.md (when using a Claude model)
#   - .github/hooks/*.json

session = await client.create_session({
    "model": "claude-sonnet-4.5",
    "working_directory": "/path/to/your/repo"  # CLI scans from here
})
```

---

### A.5 Using Skills in the SDK

The SDK supports specifying skill directories when creating a session:

```python
session = await client.create_session({
    "model": "claude-sonnet-4.5",
    "skill_directories": [
        "./.copilot_skills/pr-analyzer/SKILL.md",
        "./.copilot_skills/code-review/SKILL.md"
    ]
})
```

You can also **dynamically select** skills based on task type:

```python
# Dynamic Skill Selection Pattern
skills = []
if task_type == "code_review":
    skills.append("./.copilot_skills/code-review/SKILL.md")
elif task_type == "migration":
    skills.append("./.copilot_skills/migration/SKILL.md")
elif task_type == "ci_debugging":
    skills.append("./.copilot_skills/ci-debugging/SKILL.md")

session = await client.create_session({
    "model": "claude-sonnet-4.5",
    "skill_directories": skills
})
```

---

### A.6 Defining Custom Agents in the SDK

```typescript
// TypeScript — Register a custom agent within a session
const session = await client.createSession({
    customAgents: [{
        name: "pr-reviewer",
        displayName: "PR Reviewer",
        description: "Reviews pull requests for best practices",
        prompt: `You are an expert code reviewer.
Focus on:
- Security vulnerabilities
- Performance issues  
- Code style consistency
- Test coverage gaps`
    }]
});
```

---

### A.7 Hooks in the SDK: The Permission Handler

The SDK's primary hook mechanism is the **Permission Handler**. By default, agents **cannot** execute shell commands, read/write files, or fetch URLs — each operation must be explicitly approved via the handler:

```python
# Python — Permission Handler Pattern
def permission_handler(request, context):
    # Safe operations: always allow
    if request["kind"] == "read":
        return {"kind": "approved"}

    # Shell commands: allow only specific commands
    if request["kind"] == "shell":
        cmd = context.get("command", "")
        # Allowlist strategy
        allowed_prefixes = ["npm test", "pnpm lint", "pytest", "git status"]
        if any(cmd.startswith(prefix) for prefix in allowed_prefixes):
            return {"kind": "approved"}
        # Blocklist strategy
        if "rm -rf" in cmd or "sudo" in cmd:
            return {"kind": "denied"}

    # Default: deny
    return {"kind": "denied-interactively-by-user"}
```

```csharp
// C# — Permission Handler Pattern
SessionConfig sessionConfig = new() {
    OnPermissionRequest = async (request, invocation) => {
        if (request.Kind == "shell" && invocation.Command.Contains("rm -rf"))
            return new PermissionRequestResult { Kind = "denied" };
        if (request.Kind == "read")
            return new PermissionRequestResult { Kind = "approved" };
        return new PermissionRequestResult { Kind = "approved" };
    }
};
```

---

### A.8 MCP Server Integration

The SDK supports simultaneous connections to local and remote MCP servers:

```typescript
const session = await client.createSession({
    mcpServers: {
        // Local stdio server
        filesystem: {
            type: "stdio",
            command: "npx",
            args: ["-y", "@modelcontextprotocol/server-filesystem", "."]
        },
        // Remote HTTP server
        github: {
            type: "http",
            url: "https://api.githubcopilot.com/mcp/"
        },
        // Documentation knowledge base
        "microsoft-learn": {
            type: "http",
            url: "https://learn.microsoft.com/api/mcp"
        }
    }
});
```

---

### A.9 End-to-End Example: Automated PR Analysis System

The following production-grade example combines all components, executed daily via GitHub Actions:

```python
# analyze_prs.py — End-to-end integration example

from copilot import CopilotClient

# ── Permission Handler: read-only operations only ──
def read_only_handler(request, context):
    if request["kind"] in ["read", "search"]:
        return {"kind": "approved"}
    if request["kind"] == "shell":
        cmd = context.get("command", "")
        if cmd.startswith(("git log", "git diff", "git show")):
            return {"kind": "approved"}
    return {"kind": "denied"}


async def main():
    client = CopilotClient()
    await client.start()

    # ── Create session: assemble all components ──
    session = await client.create_session({
        # 1️⃣ Instructions: passed directly as a session parameter
        "model": "claude-sonnet-4.5",
        "instructions": """You are a code analysis specialist.
Follow these rules:
- Focus on security, performance, and maintainability
- Rate each PR on a 1-5 scale
- Provide actionable suggestions""",

        # 2️⃣ Skills: specify skill directories; loaded on-demand
        "skill_directories": [
            "./.copilot_skills/pr-analyzer/SKILL.md"
        ],

        # 3️⃣ MCP: connect to the GitHub API
        "mcp_servers": {
            "github": {
                "type": "http",
                "url": "https://api.githubcopilot.com/mcp/"
            }
        },

        # 4️⃣ Permission Handler: restrict to read-only operations
        "on_permission_request": read_only_handler
    })

    # 5️⃣ Execute the task
    result = await session.send_and_wait({
        "prompt": "Analyze all PRs merged yesterday. For each PR, provide: "
                  "1) Summary of changes "
                  "2) Security assessment "
                  "3) Performance impact "
                  "4) Quality score (1-5)"
    })

    print(result.content)
    await client.stop()
```

Corresponding GitHub Actions workflow:

```yaml
# .github/workflows/daily-pr-analysis.yml
name: Daily PR Analysis
on:
  schedule:
    - cron: '0 9 * * 1-5'  # Weekdays at 9:00 AM
jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install github-copilot-sdk
      - run: python analyze_prs.py
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

---

### A.10 SDK Integration Mechanism Reference

| SDK Mechanism | IDE Counterpart | Injection Method | Token Impact |
|--------------|-----------------|-----------------|-------------|
| `session.instructions` | `copilot-instructions.md` | Included in every invocation | **Consumed every time** |
| `session.skill_directories` | `.github/skills/` | CLI auto-discovers and loads on match | **Consumed on-demand** |
| `session.customAgents` | `.github/agents/*.agent.md` | Registered at session creation | **Consumed once selected** |
| `session.customAgents[].agents` | Sub-agent whitelist | Invoked in isolated context when parent delegates | **Independent consumption (does not accumulate on parent session)** |
| `session.on_permission_request` | Hooks (`PreToolUse`) | Intercepts before tool invocations | **0 tokens** |
| `session.mcp_servers` | MCP server configuration | Connected at session creation | Tool descriptions consume tokens |
| Filesystem auto-discovery | `AGENTS.md`, `.instructions.md`, `.github/hooks/*.json` | CLI scans the working directory | Same behavior as IDE |
| Event listeners (`session.on()`) | Hook lifecycle events | `assistant.message`, `session.idle`, tool events | Application-level; no token impact |

---

### A.11 Multi-Agent Orchestration via Microsoft Agent Framework

The **Microsoft Agent Framework (MAF)** — the unified successor to Semantic Kernel and AutoGen — enables composing Copilot agents with agents from other providers. Dedicated integration packages are available for .NET and Python; TypeScript, Go, and Java can use the SDK directly. [[REF-33]](#references)

```python
# Sequential Pipeline: multi-agent collaboration
from copilot import CopilotClient
from microsoft.agents.ai import AIAgent

# Wrap Copilot SDK client as a MAF agent
client = CopilotClient()
await client.start()
copilot_agent = client.as_agent(
    instructions="Review for technical accuracy against the codebase.",
    tools=[search_codebase_tool],
    on_permission_request=read_only_handler
)

# Compose with Azure OpenAI agent
from microsoft.agents.ai.azure import AzureOpenAIAgent

writer = AzureOpenAIAgent(
    instructions="Write clear, concise technical documentation."
)

# Sequential Pipeline
draft = await writer.run("Write release notes for v2.0")
reviewed = await copilot_agent.run(f"Review this for accuracy: {draft}")
```

GitHub Copilot agents implement the same `AIAgent` interface as other agent types, enabling free composition across sequential, concurrent, handoff, and group chat workflows.

---

> **SDK integration core principle:** Instructions provide foundational context, Skills provide on-demand knowledge, Permission Handlers enforce safety rules, Hooks provide deterministic lifecycle control, MCP supplies external tools, Sub-agents enable automated divide-and-conquer, and Plugins package it all for distribution. The SDK lets you assemble all of these within a single session to build truly agentic applications.

---

## References

The content of this guide is based on the following official documentation and sources, organized by chapter:

### Instructions (Chapter 2)

- **[REF-1]** GitHub Docs — *Adding repository custom instructions for GitHub Copilot*
  https://docs.github.com/en/copilot/customizing-copilot/adding-custom-instructions-for-github-copilot

- **[REF-2]** GitHub Docs — *Adding personal custom instructions for GitHub Copilot*
  https://docs.github.com/en/copilot/customizing-copilot/adding-personal-custom-instructions-for-github-copilot

- **[REF-3]** GitHub Docs — *Configure custom instructions for GitHub Copilot*
  https://docs.github.com/en/copilot/how-tos/configure-custom-instructions

- **[REF-4]** GitHub Docs — *Adding custom instructions for GitHub Copilot CLI*
  https://docs.github.com/en/copilot/how-tos/copilot-cli/add-custom-instructions

- **[REF-5]** GitHub Docs — *Custom agents configuration*
  https://docs.github.com/en/copilot/reference/custom-agents-configuration

### Agent Skills (Chapter 3)

- **[REF-6]** GitHub Docs — *About Agent Skills*
  https://docs.github.com/en/copilot/concepts/agents/about-agent-skills

- **[REF-7]** VS Code Docs — *Use Agent Skills in VS Code*
  https://code.visualstudio.com/docs/copilot/customization/agent-skills

### Custom Agents (Chapter 4)

- **[REF-8]** GitHub Docs — *About custom agents*
  https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-custom-agents

- **[REF-9]** GitHub Docs — *Creating custom agents for Copilot coding agent*
  https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/create-custom-agents

- **[REF-10]** VS Code Docs — *Custom agents in VS Code*
  https://code.visualstudio.com/docs/copilot/customization/custom-agents

### Sub-agents (Sections 4.3–4.7)

- **[REF-11]** VS Code Docs — *Subagents in Visual Studio Code*
  https://code.visualstudio.com/docs/copilot/agents/subagents

- **[REF-12]** VS Code Blog — *A Unified Experience for all Coding Agents* (November 2025)
  https://code.visualstudio.com/blogs/2025/11/03/unified-agent-experience

- **[REF-13]** VS Code Blog — *Your Home for Multi-Agent Development* (February 2026)
  https://code.visualstudio.com/blogs/2026/02/05/multi-agent-development

- **[REF-14]** GitHub Docs — *Creating and using custom agents for GitHub Copilot CLI*
  https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli

### Hooks (Chapter 6)

- **[REF-15]** GitHub Docs — *About hooks*
  https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-hooks
  Hook type overview: sessionStart, sessionEnd, userPromptSubmitted, preToolUse, postToolUse, agentStop, subagentStop. JSON configuration format.

- **[REF-16]** GitHub Docs — *Using hooks with GitHub Copilot agents*
  https://docs.github.com/en/copilot/how-tos/use-copilot-agents/coding-agent/use-hooks
  Hook configuration in `.github/hooks/` and troubleshooting.

- **[REF-17]** GitHub Docs — *Hooks configuration*
  https://docs.github.com/en/copilot/reference/hooks-configuration
  Complete hooks configuration reference, including input/output JSON formats and advanced patterns for each hook type.

- **[REF-18]** VS Code Docs — *Customize AI in Visual Studio Code* (Hooks section)
  https://code.visualstudio.com/docs/copilot/customization/overview

- **[REF-29]** VS Code Docs — *Agent hooks in Visual Studio Code (Preview)*
  https://code.visualstudio.com/docs/copilot/customization/hooks
  Complete VS Code hook documentation: 8 lifecycle events, JSON I/O protocol, exit code semantics, Stop hook loop control, SubagentStart/SubagentStop, PreCompact, agent-scoped hooks.

### Agent Execution Environments (Chapter 5)

- **[REF-25]** VS Code Docs — *Using agents in Visual Studio Code*
  https://code.visualstudio.com/docs/copilot/agents/overview
  Four agent environments (Local, CLI, Cloud, Third-party), permission levels, cross-environment handoffs.

- **[REF-26]** GitHub Docs — *Allowing GitHub Copilot CLI to work autonomously*
  https://docs.github.com/en/copilot/concepts/agents/copilot-cli/autopilot
  Autopilot mode documentation: fully autonomous execution, `--allow-all`/`--yolo`, max continuation limits.

- **[REF-27]** VS Code Docs — *Copilot CLI sessions in Visual Studio Code*
  https://code.visualstudio.com/docs/copilot/agents/copilot-cli
  CLI sessions in VS Code, worktree isolation, remote control via `/remote on`.

- **[REF-28]** GitHub Changelog — *GitHub Copilot CLI is now generally available* (February 2026)
  https://github.blog/changelog/2026-02-25-github-copilot-cli-is-now-generally-available/
  Built-in specialized agents (Explore, Task, Code Review, Plan), background delegation, `/fleet`, plugins.

### Agent Plugins (Chapter 7)

- **[REF-30]** VS Code Docs — *Agent plugins in VS Code (Preview)*
  https://code.visualstudio.com/docs/copilot/customization/agent-plugins
  Plugin format, marketplace discovery, installation, hook bundling, MCP server bundling.

- **[REF-31]** GitHub Blog — *Enterprise-managed plugins for GitHub Copilot CLI* (May 2026)
  Referenced via SmartScope analysis: https://smartscope.blog/en/generative-ai/github-copilot/copilot-cli-enterprise-managed-plugins/

### Overall Architecture and Workflow Design (Chapters 1, 8, 9)

- **[REF-19]** VS Code Docs — *Customize AI in Visual Studio Code*
  https://code.visualstudio.com/docs/copilot/customization/overview

- **[REF-20]** VS Code Docs — *Set up a context engineering flow in VS Code*
  https://code.visualstudio.com/docs/copilot/guides/context-engineering-guide

- **[REF-21]** GitHub Docs — *Best practices for using GitHub Copilot to work on tasks*
  https://docs.github.com/en/enterprise-cloud@latest/copilot/tutorials/coding-agent/get-the-best-results

### Claude Code Sub-agent Comparison (Section 4.7)

- **[REF-22]** Claude Code Docs — *Create custom subagents*
  https://code.claude.com/docs/en/sub-agents

### Platform Updates (Cross-Chapter)

- **[REF-23]** GitHub Changelog — *GitHub Copilot in Visual Studio Code, March Releases* (April 2026)
  https://github.blog/changelog/2026-04-08-github-copilot-in-visual-studio-code-march-releases/
  Autopilot mode, agent-scoped hooks, monorepo discovery, chat customizations editor.

- **[REF-24]** GitHub Changelog — *GitHub Copilot in Visual Studio — April Update* (April 2026)
  https://github.blog/changelog/2026-04-30-github-copilot-in-visual-studio-april-update/
  User-level agent definitions, expanded skill discovery paths, cloud agent integration.

### Copilot SDK (Appendix A)

- **[REF-32]** GitHub — *copilot-sdk repository*
  https://github.com/github/copilot-sdk
  Multi-platform SDK: Node.js, Python, Go, .NET, Java. Public preview. BYOK support. Bundled CLI.

- **[REF-33]** GitHub Docs — *Microsoft Agent Framework integration — Copilot SDK*
  https://docs.github.com/en/copilot/how-tos/copilot-sdk/integrations/microsoft-agent-framework
  MAF as unified successor to Semantic Kernel and AutoGen. .NET and Python integration packages.

### Community Resources

- **[REF-34]** GitHub — *Awesome GitHub Copilot*
  https://github.com/github/awesome-copilot
  Community-contributed agents, skills, instructions, plugins, hooks, and workflows. Default plugin marketplace.

---

## Change Log from February 2026 Edition

| Section | Change Type | Summary |
|---------|------------|---------|
| Chapter 1 | **Updated** | Added Agent Plugins as sixth core component |
| Chapter 3 | **Updated** | Added multi-directory skill discovery paths (`.claude/skills/`, `.agents/skills/`, user-level) |
| Chapter 4.1 | **Updated** | Added `hooks` field to agent configuration |
| Chapter 4.7 | **Updated** | Revised Claude Code comparison table (agent-scoped hooks, permission model, user-level agents) |
| Chapter 4.8 | **New** | Agent-scoped hooks in YAML frontmatter |
| Chapter 5 | **New** | Agent Execution Environments: Local, CLI, Cloud, Third-party; autonomy levels; cross-environment handoffs; built-in specialized agents |
| Chapter 6 | **Rewritten** | Hooks expanded from 6 to 8 event types; tool-level granularity; JSON I/O protocol; exit code semantics; Stop hook loop control; SubagentStart/SubagentStop; PreCompact; full hook communication reference; Claude Code comparison updated to reflect convergence |
| Chapter 7 | **New** | Agent Plugins: formats, marketplace, installation, enterprise-managed distribution |
| Chapter 8 | **Updated** | Added Hooks and Plugins to the layered model and placement reference |
| Chapter 9 | **Updated** | Added `.github/hooks/` directory and hook file examples |
| Chapter 10 | **Updated** | Added Stop hook continuation cost note; plugin disable guidance |
| Chapter 11 | **Updated** | Added Plugin, Autopilot, and enterprise governance security considerations; sandbox MCP; hook security |
| Appendix A | **Updated** | SDK now public preview; added Java support; BYOK; bundled CLI; MAF renamed as successor to Semantic Kernel + AutoGen; event listener model |
| References | **Expanded** | Added 12 new references (REF-23 through REF-34) |

---

*— END —*
