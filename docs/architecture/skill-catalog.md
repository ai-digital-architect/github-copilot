---
post_title: "Skill Catalog"
author1: "copilot-architecture"
post_slug: "skill-catalog"
microsoft_alias: "copilot"
featured_image: ""
categories: ["architecture"]
tags: ["skills", "copilot", "knowledge"]
ai_note: "AI-generated architecture documentation"
summary: >
  Complete skill catalog with loading behavior, token
  budgets, and trigger keyword optimization.
post_date: "2025-07-17"
---

## :books: Skill Loading Model

```mermaid
graph LR
    A[User Message] --> B{Description Match?}
    B -->|Yes| C[Load Body]
    B -->|No| D[Skip]
    C --> E{References Needed?}
    E -->|Yes| F[Load References]
    E -->|No| G[Use Body Only]
```

### Tier 1: Metadata (Always Loaded)
- `name` and `description` from YAML frontmatter
- ~50 tokens per skill
- Total: 19 × 50 = ~950 tokens always-on

### Tier 2: Body (On-Demand)
- Loaded when description matches user query
- Recommended: under 500 tokens
- Hard limit: 5,000 tokens

### Tier 3: References (Explicit)
- Loaded only when body requests them
- Located in `references/` subdirectory

## :clipboard: Skill Inventory

### Loop Skills
| Skill | Tokens | Triggers |
|-------|--------|----------|
| ralph-loop | ~240 | loop, iterate |
| ralph-init | ~163 | initialize, start |
| ralph-status | ~108 | status, progress |

### AWS Skills
| Skill | Tokens | Triggers |
|-------|--------|----------|
| analyze-aws-infra | ~165 | AWS, infra |
| discover-repos | ~60 | discover, repos |
| extract-single-repo | ~78 | extract, repo |
| generate-diagram | ~93 | diagram, drawio |
| well-architected-review | ~70 | WAF, review |

### Enrichment Skills
| Skill | Tokens | Triggers |
|-------|--------|----------|
| cicd-analysis | ~133 | CI/CD, pipeline |
| runtime-mapping | ~108 | runtime, map |
| monitoring-audit | ~130 | monitoring |

### Pattern Skills
| Skill | Tokens | Triggers |
|-------|--------|----------|
| pipeline-standards | ~123 | pipeline, stages |
| parallel-contract | ~145 | parallel, fan-out |
| quality-rubric | ~133 | quality, score |
| migration-patterns | ~143 | migrate |
| project-scaffold | ~133 | scaffold, template |
| postmortem-template | ~163 | postmortem |
| ci-debugging | ~105 | CI, failure |
| env-baseline | ~160 | environment |
