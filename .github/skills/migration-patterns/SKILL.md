---
name: migration-patterns
description: >
  Patterns and checklist for incremental module migration. Defines
  dependency ordering, compatibility shims, and rollback procedures.
  Use when migrating codebases module-by-module.
---

## :1234: Dependency Order

Migrate in dependency order (leaves first):

1. Identify module dependency graph
2. Topologically sort modules
3. Migrate leaf modules first
4. Work upward toward root modules

## :repeat: Per-Module Checklist

For each module:

- [ ] Create compatibility shim for old API
- [ ] Migrate implementation
- [ ] Update imports in dependent modules
- [ ] Run full test suite
- [ ] Remove compatibility shim after all dependents migrate

## :rewind: Rollback

If a module migration fails:

1. Revert the module's files
2. Restore compatibility shim
3. Log failure reason
4. Continue with next module or stop