---
name: extract-single-repo
description: >
  Extracts AWS infrastructure data from a single Terraform repository.
  Trigger when asked to "extract repo", "analyze a single repo", or
  "re-run extraction for a specific repo".
---

## :package: Single Repo Extraction

### Procedure
1. Read all `.tf` files in the specified repo path
2. Extract providers, resources, modules, outputs
3. Map cross-repo references (remote state, SSM)
4. Compute resilience indicators
5. Write JSON to `extractions/<repo-name>.json`
6. Validate: `jq empty extractions/<repo-name>.json`
