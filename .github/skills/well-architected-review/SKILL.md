---
name: well-architected-review
description: >
  Runs AWS Well-Architected Framework review against the unified
  architecture model. Trigger when asked to "run WAF review",
  "well-architected analysis", or "evaluate architecture".
---

## :shield: Well-Architected Review

### Procedure
1. Read `output/unified-architecture.json`
2. Evaluate against 6 WAF pillars (1-5 score each)
3. Generate findings with resource addresses and severity
4. Write: `output/well-architected-report.md`
5. Write: `output/well-architected-findings.json`
