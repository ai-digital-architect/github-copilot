---
name: analyze-aws-infra
description: >
  Full AWS infrastructure analysis pipeline across 30+ Terraform repos.
  Extracts resources, synthesizes unified model, generates draw.io diagram,
  and runs Well-Architected review. Trigger when asked to "analyze
  infrastructure", "run the pipeline", or "review AWS architecture".
---

## :building_construction: AWS Infrastructure Analysis Pipeline

### Pipeline Phases
1. **Discovery**: Scan `repos/` for Terraform repositories
2. **Extraction (Map)**: One sub-agent per repo extracts resources
3. **Synthesis (Reduce)**: Merge all extractions into unified model
4. **Diagram**: Generate draw.io XML with AWS stencils
5. **Analysis**: Well-Architected Framework review
6. **Enhancement**: Overlay findings on diagram

### Key Rules
- Read `.tf` files directly — never use Terraform CLI
- Validate JSON: `jq empty <file>`
- Validate XML: `python3 -c "import xml.etree.ElementTree as ET; ET.parse('<file>')"`
- Cell IDs: resource address with dots replaced by dashes

### References
For AWS stencil styles, see
[references/aws-stencils.md](./references/aws-stencils.md)
