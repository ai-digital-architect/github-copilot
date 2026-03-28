---
post_title: "Project Standards"
author1: "copilot-architecture"
post_slug: "project-standards"
microsoft_alias: "copilot"
featured_image: ""
categories: ["standards"]
tags: ["copilot", "conventions"]
ai_note: "AI-generated project standards"
summary: "Global coding standards for the GitHub Copilot customization workspace"
post_date: "2026-03-28"
---

## :dart: Tech Stack

- Use TypeScript strict mode for all `.ts`/`.tsx` files
- Use Python 3.12+ with type hints for all `.py` files
- Prefer pnpm over npm for package management

## :white_check_mark: Code Quality

- All API endpoints must include OpenAPI annotations
- Write unit tests for every new function (pytest / vitest)
- Follow conventional commits format
- Never commit secrets or API keys

## :arrows_counterclockwise: Loop-Aware Conventions

- NEVER assume a feature is not implemented — always search first
- Commit after each successfully tested change
- If tests fail, fix the failure before moving to the next task
- Do not accumulate large diffs — commit incrementally

## :warning: Explicit Anti-patterns

- Do not use `any` type (use `unknown` and narrow)
- Do not duplicate existing utilities — search before implementing
- Do not skip tests
