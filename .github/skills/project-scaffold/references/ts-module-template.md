---
name: TypeScript Module Template
description: Reference template for TypeScript module scaffolding.
---

## Structure

```
src/<module-name>/
├── index.ts          # Public API exports
├── types.ts          # Type definitions
├── <module-name>.ts  # Main implementation
└── __tests__/
    └── <module-name>.test.ts
```

## index.ts

Export only the public API surface.

## types.ts

Define all types and interfaces used by the module.