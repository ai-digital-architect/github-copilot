---
post_title: "Agent Architecture"
author1: "copilot-architecture"
post_slug: "agent-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["agents", "copilot", "delegation"]
ai_note: "AI-generated architecture documentation"
summary: >
  Complete agent dependency graph with parent-child
  relationships, handoff chains, sub-agent isolation,
  and model selection rationale.
post_date: "2025-07-17"
---

## :link: Agent Dependency Graph

```mermaid
graph TB
    subgraph "Continuous Loop"
        RP[Ralph Planner] -->|handoff| RI[Ralph Iterator]
        RV[Ralph Reviewer] -->|handoff| RP
        RV -->|handoff| RI
        RI -->|sub-agent| RES[Researcher]
        RI -->|sub-agent| TR[Test Runner]
        RI -->|sub-agent| QJ[Quality Judge]
    end

    subgraph "AWS Pipeline"
        APO[AWS Pipeline Orch] -->|sub-agent| TFE[TF Repo Extractor]
        APO -->|sub-agent| AS[Arch Synthesizer]
        APO -->|sub-agent| DG[DrawIO Generator]
        APO -->|sub-agent| WAA[WAF Analyzer]
        APO -->|sub-agent| EO[Enhancement Overlayer]
    end

    subgraph "Enrichment"
        AEO[Enrichment Orch] -->|sub-agent| CA[CICD Analyzer]
        AEO -->|sub-agent| RM[Runtime Mapper]
        AEO -->|sub-agent| MA[Monitoring Auditor]
        AEO -->|sub-agent| ES[Enriched Synth]
        AEO -->|sub-agent| EDG[Enriched Diagram]
        AEO -->|sub-agent| OR[Ops Reviewer]
    end
```

## :dart: Agent Types

### Parent Agents (orchestrators)
- Have `tools: ['agent']` to invoke sub-agents
- Coordinate multi-stage workflows
- 11 parent agents in this workspace

### Sub-agents (workers)
- Invoked by parent agents only
- Single-level depth — cannot invoke sub-agents
- Isolated context boundary
- 29 sub-agents in this workspace

### Handoff Agents (human-gated)
- Transfer control via user action
- Used when human approval is required
- 5 handoff agents in this workspace

## :shield: Isolation Boundaries

Sub-agents operate in isolated context:
- Cannot see parent's full conversation
- Receive only the delegated task
- Return only their result
- Cannot invoke other sub-agents

## :robot: Model Selection

| Role | Models | Rationale |
|------|--------|-----------|
| Orchestrators | Claude Opus 4.5 | Complex coordination |
| Workers | Sonnet 4.5, GPT-4.1 | Fast execution |
| Critics | Different model | Review diversity |
