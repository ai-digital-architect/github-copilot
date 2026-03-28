---
post_title: "GitHub Copilot Customization Workspace"
author1: "copilot-architecture"
post_slug: "github-copilot-customization-workspace"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["copilot", "agents", "skills", "hooks", "customization"]
ai_note: "AI-generated workspace documentation"
summary: >
  Complete GitHub Copilot customization workspace implementing
  continuous agent loops, AWS infrastructure analysis, CI/CD
  enrichment, and 13 workflow patterns using agents, skills,
  prompts, and hooks.
post_date: "2025-07-17"
---

## :rocket: Overview

This workspace implements the GitHub Copilot Customization
Architecture — a comprehensive framework for extending GitHub
Copilot with custom agents, skills, prompts, and hooks.

### Key Capabilities

- **Continuous Agent Loop** — Autonomous iteration with
  plan/implement/test/review cycles
- **AWS Infrastructure Analysis** — Multi-repo Terraform
  parsing and architecture synthesis
- **CI/CD Enrichment** — Runtime context overlay on
  infrastructure models
- **13 Workflow Patterns** — Reusable agent compositions
  for common development tasks

## :building_construction: Architecture

The workspace uses five customization components:

| Component | Purpose | Location |
|-----------|---------|----------|
| Instructions | Always-on coding rules | `.github/copilot-instructions.md` |
| Skills | Domain knowledge packs | `.github/skills/*/SKILL.md` |
| Custom Agents | Specialized task agents | `.github/agents/*.agent.md` |
| Hooks | Zero-token safety checks | `.github/hooks/*.sh` |
| Copilot SDK | Programmatic loop control | `tools/*.py` |

## :wrench: Quick Start

### Continuous Agent Loop

```bash
# Initialize a new task
/ralph-init

# Run iterative development loop
/ralph-loop

# Check progress
/ralph-status
```

### AWS Infrastructure Analysis

```bash
# Full pipeline across all repos
/analyze-aws-infra

# Single repo extraction
/extract-repo

# Generate architecture diagram
/generate-diagram

# Well-Architected review
/well-architected-review
```

### CI/CD Enrichment

```bash
# Full enrichment pipeline
/enrich-infrastructure

# Single repo enrichment
/enrich-repo

# Operational review
/operational-review
```

### Workflow Patterns

```bash
# Map-reduce analysis
/analyze-all-modules

# Safe execution with approval
/safe-execute

# Research-first feature building
/explore-and-build

# Scaffold new features
/scaffold-feature
```

## :file_folder: Project Structure

```
.github/
├── copilot-instructions.md          # Global coding rules
├── agents/                          # 53 custom agents
│   ├── ralph-*.agent.md             # Continuous loop agents
│   ├── aws-*.agent.md               # AWS analysis agents
│   ├── *-orchestrator.agent.md      # Pipeline orchestrators
│   └── *.agent.md                   # Pattern agents
├── skills/                          # 19 skills
│   └── <skill-name>/
│       ├── SKILL.md                 # Skill definition
│       └── references/              # Supplementary docs
├── prompts/                         # 15 slash commands
│   └── *.prompt.md
├── hooks/                           # 6 safety hooks
│   └── *.sh
├── workflows/                       # CI/CD workflows
│   └── *.yml
└── instructions/                    # Formatting rules
    ├── markdown.instructions.md
    └── github-emojis.md
tools/                               # SDK scripts
├── ralph-loop-controller.py
└── triage.py
docs/
├── architecture/                    # Architecture docs
└── guides/                          # User guides
AGENTS.md                            # Autonomous agent protocol
README.md                            # This file
```

## :clipboard: Agent Catalog

### Continuous Agent Loop

| Agent | Role | Type |
|-------|------|------|
| Ralph Iterator | Primary loop orchestrator | Parent |
| Ralph Planner | Human-gated entry point | Handoff |
| Ralph Reviewer | Quality review gate | Handoff |
| Researcher | Read-only codebase search | Sub-agent |
| Test Runner | Test execution | Sub-agent |
| Quality Judge | LLM-as-judge scoring | Sub-agent |

### AWS Infrastructure Analysis

| Agent | Role | Type |
|-------|------|------|
| AWS Pipeline Orchestrator | Full pipeline coordinator | Parent |
| TF Repo Extractor | Terraform file parser | Sub-agent |
| Architecture Synthesizer | Unified model builder | Sub-agent |
| DrawIO Generator | Diagram creation | Sub-agent |
| Well-Architected Analyzer | WAF review | Sub-agent |
| Enhancement Overlayer | Finding annotation | Sub-agent |

### CI/CD Enrichment

| Agent | Role | Type |
|-------|------|------|
| AWS Enrichment Orchestrator | Enrichment coordinator | Parent |
| CICD Analyzer | Pipeline analysis | Sub-agent |
| Runtime Mapper | Connection mapping | Sub-agent |
| Monitoring Auditor | Observability audit | Sub-agent |
| Enriched Synthesizer | Enriched model merge | Sub-agent |
| Enriched Diagram Generator | Updated diagrams | Sub-agent |
| Operational Reviewer | Ops review | Sub-agent |

### Sequential Pipeline

| Agent | Role | Type |
|-------|------|------|
| Pipeline Orchestrator | Stage coordinator | Parent |
| Schema Designer | Database schema | Sub-agent |
| Entity Builder | ORM models | Sub-agent |
| API Builder | REST endpoints | Sub-agent |
| UI Builder | Frontend components | Sub-agent |
| Test Writer | Test coverage | Sub-agent |

### Parallel Fan-out/Fan-in

| Agent | Role | Type |
|-------|------|------|
| Fan-out Coordinator | Parallel coordinator | Parent |
| Module Worker | Independent worker | Sub-agent |
| Merge Agent | Result reconciliation | Sub-agent |

### Self-Reflection Loop

| Agent | Role | Type |
|-------|------|------|
| Quality Coder | Code + review loop | Parent |
| Critic | Quality scoring | Sub-agent |

### Map-Reduce

| Agent | Role | Type |
|-------|------|------|
| Map-Reduce Coordinator | Map-reduce orchestrator | Parent |
| Item Worker | Single item processor | Sub-agent |
| Result Reducer | Result aggregator | Sub-agent |

### Human-in-the-Loop

| Agent | Role | Type |
|-------|------|------|
| Proposer | Read-only planner | Handoff |
| Executor | Approved implementer | Handoff |

### Explore-then-Implement

| Agent | Role | Type |
|-------|------|------|
| Feature Builder | Research-first builder | Parent |
| Explore Researcher | Codebase explorer | Sub-agent |
| Explore Implementer | Code writer | Sub-agent |

### Incremental Migration

| Agent | Role | Type |
|-------|------|------|
| Migration Coordinator | Module-by-module coordinator | Parent |
| Module Migrator | Single module migrator | Sub-agent |

### Contract Testing

| Agent | Role | Type |
|-------|------|------|
| Contract Tester | Contract orchestrator | Parent |
| Contract Extractor | Consumer scanner | Sub-agent |
| Contract Verifier | Backend checker | Sub-agent |

### Template Instantiation

| Agent | Role | Type |
|-------|------|------|
| Scaffolder | Boilerplate generator | Standalone |

### Postmortem Assistant

| Agent | Role | Type |
|-------|------|------|
| Postmortem Assistant | Incident analysis | Standalone |

### PR Review Pipeline

| Agent | Role | Type |
|-------|------|------|
| PR Review Orchestrator | Review coordinator | Parent |
| Diff Analyzer | Change analysis | Sub-agent |
| Security Reviewer | Vulnerability scan | Sub-agent |
| Style Checker | Code style review | Sub-agent |
| Coverage Checker | Test coverage check | Sub-agent |
| Review Summarizer | Verdict aggregator | Sub-agent |

### Build Failure Triage

| Agent | Role | Type |
|-------|------|------|
| Build Triager | CI failure diagnosis | Standalone |

### Environment Parity

| Agent | Role | Type |
|-------|------|------|
| Env Parity Checker | Config drift detection | Standalone |

## :puzzle_piece: Skill Catalog

| Skill | Purpose |
|-------|---------|
| ralph-loop | Iteration protocol and bounds |
| ralph-init | Project initialization conventions |
| ralph-status | Progress reporting format |
| analyze-aws-infra | AWS pipeline + stencil reference |
| discover-repos | Repository discovery patterns |
| extract-single-repo | Single repo extraction rules |
| generate-diagram | Draw.io diagram conventions |
| well-architected-review | WAF six-pillar review |
| cicd-analysis | CI/CD pipeline analysis |
| runtime-mapping | Runtime connection mapping |
| monitoring-audit | Observability audit patterns |
| pipeline-standards | Sequential pipeline conventions |
| parallel-contract | Fan-out worker isolation rules |
| quality-rubric | Self-reflection scoring rubric |
| migration-patterns | Incremental migration patterns |
| project-scaffold | Feature scaffolding templates |
| postmortem-template | Incident postmortem framework |
| ci-debugging | Build failure triage patterns |
| env-baseline | Environment parity baseline |

## :zap: Prompt Catalog

| Command | Description |
|---------|-------------|
| `/ralph-init` | Initialize a new task |
| `/ralph-loop` | Run an iteration cycle |
| `/analyze-aws-infra` | Full AWS analysis pipeline |
| `/discover-repos` | Discover Terraform repos |
| `/extract-repo` | Extract single repo |
| `/generate-diagram` | Generate architecture diagram |
| `/well-architected-review` | Run WAF review |
| `/enrich-infrastructure` | Full enrichment pipeline |
| `/enrich-repo` | Enrich single repo |
| `/operational-review` | Run operational review |
| `/analyze-all-modules` | Map-reduce module analysis |
| `/safe-execute` | Human-approved execution |
| `/explore-and-build` | Research-first feature build |
| `/scaffold-feature` | Generate feature boilerplate |

## :shield: Hook Catalog

| Hook | Event | Purpose |
|------|-------|---------|
| loop-safety | PreToolUse | Block dangerous shell commands |
| backpressure-on-write | PostToolUse | Lint/typecheck after writes |
| auto-commit-on-green | PostToolUse | Auto-commit on passing tests |
| validate-extraction-json | PostToolUse | Validate extraction schema |
| validate-drawio-xml | PostToolUse | Validate XML with Python ET |
| validate-enrichment-json | PostToolUse | Validate enrichment schema |

## :bulb: Architecture Decisions

### Sub-agents over Handoffs for Automation

Sub-agents provide agent-driven delegation with isolated
context — ideal for automated pipelines. Handoffs are
reserved for human-gated workflows where user approval
is required.

### Single-level Agent Depth

Sub-agents cannot invoke other sub-agents. This prevents
context explosion and ensures predictable token costs.
Orchestrators coordinate all sub-agents directly.

### Zero-token Hooks

Hook scripts run deterministically without consuming
model tokens. They enforce safety boundaries (blocking
dangerous commands) and quality gates (linting after writes)
at the infrastructure level.

### Three-tier Skill Loading

Skills load metadata (name + description) always, body
content on-demand when triggered, and references only
when explicitly requested. This optimizes token budget.

## :warning: Known Limitations

- **No terraform CLI** — Terraform files are parsed via
  HCL regex and AST, not `terraform` commands
- **No xmllint** — XML validation uses Python's
  `xml.etree.ElementTree`
- **Single-level depth** — Sub-agents cannot delegate
  to other sub-agents
- **30K char limit** — Agent prompts must stay under
  30,000 characters
- **Token budgets** — Skills body under 5,000 tokens,
  instructions under 500 tokens
