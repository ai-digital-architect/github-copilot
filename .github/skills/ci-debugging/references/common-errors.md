---
name: Common CI Errors
description: Reference catalog of common CI build errors and fixes.
---

## Compile Errors

| Error Pattern | Likely Cause | Fix |
|---------------|-------------|-----|
| `Cannot find module` | Missing dependency | `pnpm install` or add to package.json |
| `Type error` | Type mismatch | Fix types at the source |
| `SyntaxError` | Invalid syntax | Check recent changes |

## Test Failures

| Error Pattern | Likely Cause | Fix |
|---------------|-------------|-----|
| `Timeout` | Slow test or infinite loop | Add timeout, fix loop |
| `AssertionError` | Logic error | Fix implementation |
| `ECONNREFUSED` | Missing service | Start service or mock |

## Lint Errors

| Error Pattern | Likely Cause | Fix |
|---------------|-------------|-----|
| `no-unused-vars` | Dead code | Remove or use variable |
| `no-any` | Using `any` type | Use `unknown` and narrow |