---
post_title: "AWS Infrastructure Analysis Guide"
author1: "copilot-architecture"
post_slug: "aws-infrastructure-analysis"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["aws", "terraform", "analysis"]
ai_note: "AI-generated user guide"
summary: "Running the AWS analysis pipeline, single repo extraction, and understanding output."
post_date: "2025-07-17"
---

## :dart: Overview

The AWS infrastructure analysis pipeline processes Terraform
repositories through four stages:

1. **Extract** — parse `.tf` files and collect resource
   definitions
2. **Synthesize** — merge extractions into a unified
   architecture model
3. **Diagram** — generate a draw.io XML visualization
4. **Review** — run an AWS Well-Architected Framework
   assessment

## :file_folder: Preparation

1. Place your Terraform repositories under the `repos/`
   directory:

   ```text
   repos/
     repo-a/
       main.tf
       variables.tf
     repo-b/
       main.tf
   ```

2. Each repository must contain at least one `.tf` file.
3. Run `/discover-repos` to generate the repository manifest.

## :rocket: Full Pipeline

1. Open the Copilot chat panel.
2. Run `/analyze-aws-infra` to execute the full pipeline.
3. The pipeline processes each stage sequentially:
   - **Discovery** — scans `repos/` for Terraform projects
   - **Extraction** — parses each repo and produces JSON
   - **Synthesis** — merges all extractions into a unified
     model
   - **Diagram** — generates a `.drawio` file
   - **Review** — produces a Well-Architected findings report

## :mag: Single Repo

To analyze a single repository without running the full
pipeline:

1. Run `/extract-repo` and specify the target repository.
2. The extraction produces a JSON file in the output
   directory.
3. Re-run synthesis and diagram generation separately if
   needed.

## :art: Diagrams

1. Run `/generate-diagram` to produce a draw.io XML file.
2. Open the `.drawio` file in VS Code with the Draw.io
   Integration extension or in the draw.io desktop app.
3. The diagram includes:
   - VPC boundaries and subnet layouts
   - Compute resources (EC2, ECS, Lambda)
   - Data stores (RDS, DynamoDB, S3)
   - Networking components (ALB, API Gateway, CloudFront)

## :clipboard: Reports

1. Run `/well-architected-review` to generate a WAF analysis.
2. The report covers five pillars:
   - Operational Excellence
   - Security
   - Reliability
   - Performance Efficiency
   - Cost Optimization
3. Each finding includes severity, description, and
   recommended remediation.

## :package: Output

The pipeline produces the following artifacts:

| Artifact | Format | Location |
|---|---|---|
| Per-repo extraction | JSON | `output/extractions/` |
| Unified model | JSON | `output/unified-model.json` |
| Architecture diagram | `.drawio` XML | `output/diagram.drawio` |
| WAF report | Markdown | `output/waf-report.md` |

## :warning: Troubleshooting

### Common Issues

| Symptom | Cause | Fix |
|---|---|---|
| No `.tf` files found | Repository missing Terraform files or wrong directory structure | Verify repos are placed directly under `repos/` and contain `.tf` files |
| XML validation errors | Malformed diagram output | Re-run `/generate-diagram`; do not use `xmllint` — use Python `xml.etree.ElementTree` for validation |
| Incomplete extraction | Terraform modules referencing external sources | Ensure all referenced modules are available locally or pinned to specific versions |
| Synthesis fails | Conflicting resource names across repos | Check extraction JSON for duplicate resource identifiers and rename as needed |
