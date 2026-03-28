---
name: postmortem-template
description: >
  Template and framework for incident postmortem documents. Includes
  sections for timeline, root cause analysis (5 Whys), contributing
  factors, and prioritized action items.
  Use when drafting postmortem documents.
---

## :page_facing_up: Postmortem Sections

1. **Summary** — One-paragraph incident summary
2. **Impact** — Users affected, duration, severity
3. **Timeline** — Timestamped sequence of events
4. **Root Cause** — 5 Whys analysis
5. **Contributing Factors** — Systemic issues
6. **Action Items** — Prioritized fixes

## :thinking: 5 Whys Framework

1. Why did the incident happen? → Answer 1
2. Why did Answer 1 happen? → Answer 2
3. Why did Answer 2 happen? → Answer 3
4. Why did Answer 3 happen? → Answer 4
5. Why did Answer 4 happen? → Root cause

## :label: Action Item Priority

- **P0**: Must fix before next deploy
- **P1**: Fix within 1 sprint
- **P2**: Fix within 1 quarter