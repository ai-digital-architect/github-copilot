---
name: API Route Template
description: Template for scaffolding REST API route
---

## Files to Create

1. `src/routes/{{name}}.ts` — route handler
2. `src/routes/{{name}}.test.ts` — route tests
3. Update `src/routes/index.ts` — register route

## Route Handler Shape

- Export default router with CRUD operations
- Include input validation middleware
- Include OpenAPI annotations
- Return consistent response envelope