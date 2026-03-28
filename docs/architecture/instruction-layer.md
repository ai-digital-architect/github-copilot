---
post_title: "Instruction Layer Architecture"
author1: "copilot-architecture"
post_slug: "instruction-layer-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["instructions", "copilot", "configuration"]
ai_note: "AI-generated architecture documentation"
summary: >
  How the six instruction types are used in this project
  with precedence, composition rules, and token budget.
post_date: "2025-07-17"
---

## :clipboard: Instruction Types

### Type 1: Repository Instructions
- **File**: `.github/copilot-instructions.md`
- **Scope**: All conversations in the repository
- **Budget**: 200-500 tokens (currently ~150)
- **Content**: Tech stack, code quality, conventions

### Type 2: File Instructions
- **File**: `.github/instructions/*.instructions.md`
- **Scope**: Files matching `applyTo` glob patterns
- **Example**: `markdown.instructions.md` for `**/*.md`

### Type 3: Skills (SKILL.md)
- **File**: `.github/skills/*/SKILL.md`
- **Scope**: Triggered by description matching
- **Loading**: Three-tier (metadata, body, references)

### Type 4: Custom Agents
- **File**: `.github/agents/*.agent.md`
- **Scope**: On explicit `@agent-name` invocation

### Type 5: Hooks
- **File**: `.github/hooks/*.sh`
- **Scope**: Pre/Post tool use events
- **Loading**: Zero tokens (shell execution)

### Type 6: AGENTS.md
- **File**: `AGENTS.md` at project root
- **Scope**: Autonomous coding agent operations
- **Budget**: 200-500 tokens

## :level_slider: Precedence Rules

```mermaid
graph LR
    A[Repository Instructions] -->|overridden by| B[File Instructions]
    B -->|overridden by| C[Agent Prompts]
    C -->|overridden by| D[User Messages]
```

## :bar_chart: Token Budget

| Type | Count | Avg Tokens | Total |
|------|-------|------------|-------|
| Repository | 1 | ~150 | ~150 |
| File Instructions | 2 | ~200 | ~400 |
| AGENTS.md | 1 | ~200 | ~200 |
| Skills metadata | 19 | ~50 | ~950 |

**Always-on overhead**: ~1,700 tokens.
