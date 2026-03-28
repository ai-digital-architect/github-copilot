---
name: API Endpoint Template
description: Reference template for REST API endpoint scaffolding.
---

## Structure

```
src/routes/<resource>/
├── route.ts    # Route definition with OpenAPI
├── handler.ts  # Request handler logic
├── schema.ts   # Request/response validation schemas
└── __tests__/
    └── <resource>.test.ts
```

## route.ts

Define routes with OpenAPI annotations.

## schema.ts

Use Zod or similar for request/response validation.