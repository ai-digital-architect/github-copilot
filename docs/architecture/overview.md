---
post_title: "Architecture Overview"
author1: "copilot-architecture"
post_slug: "architecture-overview"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["overview", "copilot", "customization"]
ai_note: "AI-generated architecture documentation"
summary: >
  High-level architecture overview of the GitHub Copilot
  customization workspace with component relationships,
  data flow, and token cost analysis.
post_date: "2025-07-17"
---

## :building_construction: System Architecture

This workspace implements the GitHub Copilot Customization
Architecture with five core components working together
to extend Copilot's capabilities.

```mermaid
graph TB
    subgraph "Instruction Layer"
        CI[copilot-instructions.md]
        II[Inline Instructions]
        FI[File Instructions]
    end
    subgraph "Agent Layer"
        PA[Parent Agents]
        SA[Sub-agents]
        HA[Handoff Agents]
    end
    subgraph "Knowledge Layer"
        SK[Skills / SKILL.md]
        RF[References]
    end
    subgraph "Safety Layer"
        HK[Hooks]
        VS[.vscode/settings.json]
    end
    subgraph "Automation Layer"
        SDK[Copilot SDK]
        GHA[GitHub Actions]
    end

    CI --> PA
    SK --> PA
    PA --> SA
    PA --> HA
    HK --> VS
    SDK --> PA
    GHA --> SDK
    RF --> SK
```

## :arrows_counterclockwise: Component Relationships

| Component | Feeds Into | Fed By |
|-----------|-----------|--------|
| Instructions | Agent context | Repository rules |
| Skills | Agent knowledge | Reference docs |
| Agents | Task execution | Instructions + Skills |
| Hooks | Safety enforcement | VS Code settings |
| SDK | Loop automation | GitHub Actions |

## :zap: Data Flow

The system processes requests through three main
pipelines:

1. **Continuous Loop** — SDK triggers agent iterations
   until task completion
2. **Analysis Pipeline** — Multi-repo extraction,
   synthesis, and diagram generation
3. **Pattern Execution** — Reusable agent compositions
   for common development tasks

## :dart: Token Cost Analysis

| Component | Budget | Loaded |
|-----------|--------|--------|
| copilot-instructions.md | 200-500 tokens | Always |
| SKILL.md metadata | ~50 tokens each | Always |
| SKILL.md body | < 500 tokens each | On-demand |
| Agent prompts | < 30K chars each | On invocation |
| Hooks | 0 tokens | Never (deterministic) |
