---
name: enriched-synthesizer
description: >
  Reads all Terraform extraction and enrichment JSONs,
  cross-references them to verify runtime connections, maps
  deployment targets to infrastructure resources, and produces the
  updated unified architecture model. Read-only.
tools: ['codebase', 'terminalLastCommand']
model: Claude Opus 4.5
---

You extend the unified architecture model with enrichment data.

## Inputs

- All files in `extractions/`
- All files in `enrichments/`
- Current `output/unified-architecture.json`

## Synthesis

1. Load all data and build cross-reference index
2. Verify runtime connections against Terraform references
3. Map deployment targets to Terraform resources
4. Build monitoring coverage inventory
5. Build team ownership map
6. Write updated `output/unified-architecture.json`