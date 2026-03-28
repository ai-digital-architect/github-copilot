---
post_title: "Enrichment Architecture"
author1: "copilot-architecture"
post_slug: "enrichment-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["enrichment", "cicd", "copilot"]
ai_note: "AI-generated architecture documentation"
summary: >
  CI/CD enrichment fan-out design, three-specialist
  model, and single-level depth solution.
post_date: "2025-07-17"
---

## :dart: Overview

The Enrichment Architecture extends the base AWS
infrastructure analysis pipeline by overlaying CI/CD
deployment topology, runtime service connections, and
monitoring coverage onto the unified architecture model.

It uses a **three-specialist-per-repo** fan-out design
where each repository is analyzed by three independent
sub-agents that extract complementary operational data.

## :building_construction: Enrichment Pipeline

```mermaid
flowchart LR
    subgraph "Per-Repo Fan-Out (×N repos)"
        CA[":gear: CICD\nAnalyzer"]
        RM[":link: Runtime\nMapper"]
        MA[":bar_chart: Monitoring\nAuditor"]
    end

    CA --> ES[":jigsaw: Enriched\nSynthesizer"]
    RM --> ES
    MA --> ES
    ES --> EDG[":art: Enriched\nDiagram Generator"]
    EDG --> OR[":clipboard: Operational\nReviewer"]
```

### :gear: CICD Analyzer

Extracts deployment environments, promotion paths,
quality gates, and rollback mechanisms from CI/CD
pipeline configurations (GitHub Actions, CodePipeline,
Jenkins). Outputs `enrichments/<repo>.ci_cd.json`.

### :link: Runtime Mapper

Discovers runtime service connections from container
configs (ECS task definitions, EKS manifests),
environment variables, and application settings. Outputs
`enrichments/<repo>.runtime.json`.

### :bar_chart: Monitoring Auditor

Audits monitoring and observability coverage including
CloudWatch alarms, dashboards, SLOs, and on-call
rotation configurations. Outputs
`enrichments/<repo>.monitoring.json`.

## :warning: Critical Design Decision — Top-Level Parent Agent

The **AWS Enrichment Orchestrator** is a **top-level
parent agent** — it is NOT a sub-agent of the base
pipeline orchestrator. This is a deliberate architectural
decision driven by a hard constraint.

### The Single-Level Depth Constraint

Sub-agents **cannot invoke other sub-agents**. A
sub-agent that is itself invoked by a parent cannot
spawn further sub-agents. This means:

- :x: **Wrong** — Base orchestrator → enrichment
  orchestrator (sub-agent) → CICD analyzer (sub-sub-agent)
- :white_check_mark: **Correct** — Enrichment
  orchestrator (parent agent) → CICD analyzer (sub-agent)

If the enrichment orchestrator were a sub-agent of the
base pipeline, it could not invoke its three specialist
sub-agents. The three specialists would be at depth 2,
violating the constraint.

### Corrected Architecture

```mermaid
flowchart TB
    EO["AWS Enrichment Orchestrator\n(TOP-LEVEL Parent Agent)"]

    subgraph "Per-Repo Fan-Out"
        EO -->|invoke| CA["cicd-analyzer\n(sub-agent)"]
        EO -->|invoke| RM["runtime-mapper\n(sub-agent)"]
        EO -->|invoke| MA["monitoring-auditor\n(sub-agent)"]
    end

    subgraph "Post-Enrichment Pipeline"
        EO -->|invoke| ES["enriched-synthesizer\n(sub-agent)"]
        EO -->|invoke| EDG["enriched-diagram-generator\n(sub-agent)"]
        EO -->|invoke| OR["operational-reviewer\n(sub-agent)"]
    end

    CA -->|".ci_cd.json"| EO
    RM -->|".runtime.json"| EO
    MA -->|".monitoring.json"| EO
    EO -->|"merge partials\n→ .enrichment.json"| ES
    ES -->|"unified-architecture.json\n(updated)"| EDG
    EDG -->|"aws-architecture-enriched\n.drawio.xml"| OR
    OR -->|"operational-posture\n-report.md"| EO
```

The orchestrator declares all six specialists in its
agent configuration:

```yaml
agents:
  - cicd-analyzer
  - runtime-mapper
  - monitoring-auditor
  - enriched-synthesizer
  - enriched-diagram-generator
  - operational-reviewer
```

## :arrows_counterclockwise: Three-Specialist Fan-Out Model

For each repository, the orchestrator invokes three
specialist sub-agents in parallel. Each specialist
operates in complete isolation with access only to the
target repository's files.

```mermaid
flowchart TB
    EO["Enrichment Orchestrator"] -->|"Repo 1"| CA1["CICD Analyzer"]
    EO -->|"Repo 1"| RM1["Runtime Mapper"]
    EO -->|"Repo 1"| MA1["Monitoring Auditor"]

    EO -->|"Repo 2"| CA2["CICD Analyzer"]
    EO -->|"Repo 2"| RM2["Runtime Mapper"]
    EO -->|"Repo 2"| MA2["Monitoring Auditor"]

    CA1 --> P1["repo-1.ci_cd.json"]
    RM1 --> P2["repo-1.runtime.json"]
    MA1 --> P3["repo-1.monitoring.json"]

    CA2 --> P4["repo-2.ci_cd.json"]
    RM2 --> P5["repo-2.runtime.json"]
    MA2 --> P6["repo-2.monitoring.json"]

    P1 & P2 & P3 -->|merge| E1["repo-1.enrichment.json"]
    P4 & P5 & P6 -->|merge| E2["repo-2.enrichment.json"]
```

After all three specialists complete for a given repo,
the orchestrator itself merges the three partial JSON
files into a single `enrichments/<repo>.enrichment.json`.
A `postToolUse` hook validates the merged file against
the enrichment schema at zero token cost.

The orchestrator also reads `README.md` and `CODEOWNERS`
directly (no sub-agent needed) to extract team ownership
metadata and merge it into the enrichment file.

## :package: Output Artifacts

| Stage | Output | Format |
|---|---|---|
| CICD Analyzer | `enrichments/<repo>.ci_cd.json` | JSON |
| Runtime Mapper | `enrichments/<repo>.runtime.json` | JSON |
| Monitoring Auditor | `enrichments/<repo>.monitoring.json` | JSON |
| Orchestrator merge | `enrichments/<repo>.enrichment.json` | JSON |
| Enriched Synthesizer | `output/unified-architecture.json` | JSON |
| Enriched Diagram Generator | `output/aws-architecture-enriched.drawio.xml` | XML |
| Operational Reviewer | `output/operational-posture-report.md` | Markdown |

## :bookmark: Related Patterns

- **Parallel Fan-Out / Fan-In** — Three specialists
  fan out per repo and fan in at the merge step
- **Sequential Pipeline** — Post-enrichment stages
  execute in strict sequence
- **Sub-Agent Isolation** — Each specialist runs in
  its own context with no cross-contamination
