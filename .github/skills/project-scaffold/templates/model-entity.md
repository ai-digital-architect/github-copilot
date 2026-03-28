---
name: Model Entity Template
description: Template for scaffolding ORM model
---

## Files to Create

1. `src/models/{{Name}}.ts` — model definition
2. `src/models/{{Name}}.test.ts` — model tests
3. `migrations/{{timestamp}}_create_{{name}}.ts` — migration

## Model Shape

- Class or schema definition with typed fields
- Validation rules at the model level
- Relations defined where applicable