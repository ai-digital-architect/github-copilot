---
mode: agent
description: >
  Run the full AWS infrastructure analysis pipeline across all
  Terraform repositories.
---

Run the full AWS infrastructure analysis pipeline.

Use @aws-pipeline-orchestrator to:
1. Discover Terraform repos under `repos/`
2. Extract resources from each repo
3. Synthesize the unified architecture model
4. Generate the draw.io diagram
5. Run the Well-Architected review
6. Produce the annotated diagram with findings

${input}
