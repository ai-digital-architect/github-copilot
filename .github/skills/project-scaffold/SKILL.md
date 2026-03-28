---
name: project-scaffold
description: >
  Templates and conventions for scaffolding new features, modules,
  and services. Includes TypeScript, Python, and API templates.
  Use when creating boilerplate for new components.
---

## :file_folder: Template Selection

Choose template based on feature type:

| Type | Template | Key Files |
|------|----------|----------|
| TypeScript module | `ts-module` | index.ts, types.ts, *.test.ts |
| Python package | `py-package` | __init__.py, models.py, test_*.py |
| REST API endpoint | `api-endpoint` | route.ts, handler.ts, schema.ts, *.test.ts |

## :clipboard: Scaffold Checklist

- [ ] Create directory structure
- [ ] Generate files from template
- [ ] Register in module index
- [ ] Add route registration (if API)
- [ ] Create initial test file
- [ ] Run build to verify