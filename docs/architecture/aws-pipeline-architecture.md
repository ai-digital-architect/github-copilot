---
post_title: "AWS Pipeline Architecture"
author1: "copilot-architecture"
post_slug: "aws-pipeline-architecture"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["aws", "pipeline", "copilot"]
ai_note: "AI-generated architecture documentation"
summary: >
  Map-reduce flow across repos, sub-agent isolation,
  and extraction to synthesis pipeline.
post_date: "2025-07-17"
---

## :dart: Overview

The AWS Infrastructure Analysis pipeline implements a
**map-reduce** architecture across 30+ Terraform IaC
repositories. It produces a unified AWS architecture
diagram (draw.io XML) and a Well-Architected Framework
review — all orchestrated through GitHub Copilot's
sub-agent pattern.

The pipeline processes tens of thousands of lines of HCL
without exceeding any single context window by isolating
each repository into its own sub-agent extraction context.

## :building_construction: Pipeline Stages

The pipeline consists of five sequential stages, with the
extraction stage fanning out across all repositories in
parallel.

```mermaid
flowchart LR
    A[":mag: Discovery"] --> B[":package: Extraction\n(fan-out per repo)"]
    B --> C[":jigsaw: Synthesis"]
    C --> D[":art: Diagram\nGeneration"]
    D --> E[":shield: WAF\nReview"]
    E --> F[":sparkles: Enhancement"]

    subgraph "Map Phase"
        B
    end

    subgraph "Reduce Phase"
        C
    end
```

### :mag: Stage 1 — Discovery

Scans the `repos/` directory to build a manifest of all
Terraform repositories. Outputs `repo-manifest.json`
listing each repo path, name, and detected Terraform
root modules.

### :package: Stage 2 — Extraction (Fan-Out)

For each repository in the manifest, a dedicated
**TF Repo Extractor** sub-agent is invoked. Each
extractor runs in complete isolation — it receives only
one repository's file tree and produces a structured
JSON extraction (`extractions/<repo>.json`).

```mermaid
flowchart TB
    O["Orchestrator\n(Parent Agent)"] -->|invoke| E1["Extractor\nRepo 1"]
    O -->|invoke| E2["Extractor\nRepo 2"]
    O -->|invoke| E3["Extractor\nRepo 3"]
    O -->|invoke| EN["Extractor\nRepo N"]

    E1 --> J1["extractions/repo-1.json"]
    E2 --> J2["extractions/repo-2.json"]
    E3 --> J3["extractions/repo-3.json"]
    EN --> JN["extractions/repo-n.json"]
```

Each extractor parses `.tf` files directly using HCL
syntax analysis. It captures:

- AWS resources (type, name, configuration)
- Module references and dependencies
- Inter-resource relationships (security groups → EC2,
  subnets → VPC)
- Tagging and naming conventions

### :jigsaw: Stage 3 — Synthesis (Reduce)

The synthesizer sub-agent reads all per-repo extraction
JSON files and merges them into a single
`unified-architecture.json`. It resolves:

- Cross-repo resource references
- Shared networking (VPCs, subnets, peering)
- IAM role and policy relationships
- Duplicate or aliased resource deduplication

### :art: Stage 4 — Diagram Generation

A specialized sub-agent converts the unified model into
draw.io XML format with proper AWS stencils. The output
is importable into Lucidchart and other draw.io-compatible
tools.

### :shield: Stage 5 — WAF Review

The Well-Architected Framework reviewer sub-agent
evaluates the unified architecture against all six WAF
pillars:

- Operational Excellence
- Security
- Reliability
- Performance Efficiency
- Cost Optimization
- Sustainability

### :sparkles: Stage 6 — Enhancement

Applies resilience enhancement overlays including
multi-region posture recommendations, failover patterns,
and architectural improvement suggestions.

## :arrows_counterclockwise: Sub-Agent Isolation Benefits

Each TF Repo Extractor sub-agent processes exactly one
repository independently. This design provides critical
advantages:

- **Context isolation** — Each extractor's context window
  contains only one repo's Terraform files, preventing
  cross-contamination between repositories
- **Parallel execution** — Extractors run concurrently
  without coordination, maximizing throughput
- **Failure isolation** — A failure in one extractor does
  not affect others; the orchestrator retries only the
  failed repo
- **Token efficiency** — Each sub-agent loads only the
  Terraform files it needs, avoiding wasted tokens on
  irrelevant context
- **Deterministic output** — Each extractor produces a
  schema-validated JSON file, enforced by `postToolUse`
  hooks at zero token cost

## :warning: Constraints

Two hard constraints apply to all agents in this pipeline:

### No Terraform CLI Commands

Agents must **never** run `terraform` CLI commands
(`terraform plan`, `terraform show`, `terraform state`,
etc.). All analysis is performed by parsing `.tf` files
directly as text. This avoids:

- Requiring valid AWS credentials in the agent context
- Triggering state locks or remote backend interactions
- Unintended infrastructure changes

### No xmllint

Agents must **never** use `xmllint` for XML processing.
All XML operations (draw.io diagram validation, schema
checks) use Python's `xml.etree.ElementTree` module
instead. This avoids:

- Platform-specific `libxml2` installation dependencies
- Inconsistent behavior across macOS and Linux
- Security exposure from external binary invocations

## :gear: Orchestration Model

The parent orchestrator agent manages the full pipeline
lifecycle:

```mermaid
flowchart TB
    PA["AWS Infra Orchestrator\n(Parent Agent)"]
    PA -->|"tools: ['agent']"| D["repo-discoverer"]
    PA -->|"tools: ['agent']"| EX["tf-repo-extractor\n(×N repos)"]
    PA -->|"tools: ['agent']"| SY["architecture-synthesizer"]
    PA -->|"tools: ['agent']"| DG["diagram-generator"]
    PA -->|"tools: ['agent']"| WR["waf-reviewer"]
    PA -->|"tools: ['agent']"| EN["enhancement-agent"]

    D -->|"repo-manifest.json"| EX
    EX -->|"extractions/*.json"| SY
    SY -->|"unified-architecture.json"| DG
    DG -->|"aws-architecture.drawio.xml"| WR
    WR -->|"waf-report.md"| EN
```

The orchestrator uses `tools: ['agent']` to invoke each
sub-agent programmatically. Sub-agents are configured
with read-only tool whitelists (`tools: ['codebase']`)
except the diagram generator which requires write access
to produce the output XML file.

## :bookmark: Related Patterns

- **Map-Reduce** — The extraction fan-out / synthesis
  reduce pattern implements the classic map-reduce model
- **Sequential Pipeline** — The five stages execute in
  strict sequence with typed outputs gating each stage
- **Parallel Fan-Out / Fan-In** — The extraction phase
  fans out across repos and fans in at synthesis
