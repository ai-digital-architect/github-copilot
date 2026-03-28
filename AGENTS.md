---
post_title: "Agent Operational Procedures"
author1: "copilot-architecture"
post_slug: "agents-operational"
microsoft_alias: "copilot"
featured_image: ""
categories: ["agents"]
tags: ["copilot", "agents", "operations"]
ai_note: "AI-generated agent procedures"
summary: "Operational procedures for autonomous coding agent operation"
post_date: "2026-03-28"
---

## :dart: Project Overview

GitHub Copilot customization workspace implementing continuous
agent loops, AWS infrastructure analysis, CI/CD enrichment,
and 13 reusable workflow patterns.

## :wrench: Build and Test Commands

```bash
# TypeScript
pnpm install
pnpm build
pnpm test
pnpm lint

# Python
pip install -r requirements.txt
pytest
python -m mypy .
```

## :arrows_counterclockwise: Autonomous Loop Protocol

1. Read `fix_plan.md` for current task state
2. Implement the next pending phase
3. Run tests — fix failures before advancing
4. Update `fix_plan.md` with results
5. Repeat until all phases show `done`
6. Signal completion with `<promise>COMPLETE</promise>`

## :clipboard: Agent Operational Procedures

- Search the codebase before implementing — never assume
- Commit after each successfully tested change
- Do not accumulate large diffs — commit incrementally
- Use `unknown` instead of `any` — narrow types explicitly
- Include OpenAPI annotations on all API endpoints

## :stop_sign: Completion Signal

When ALL phases in `fix_plan.md` are `done` and ALL tests
pass, output exactly:

```
<promise>COMPLETE</promise>
```

## :shield: Safety Rules

- Never run `terraform` CLI commands
- Never use `xmllint` — use Python `xml.etree.ElementTree`
- Never commit secrets or API keys
- Never skip tests
- Never modify files outside the task scope