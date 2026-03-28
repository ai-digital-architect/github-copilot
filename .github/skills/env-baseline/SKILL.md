---
name: env-baseline
description: >
  Canonical environment configuration baseline for parity checks.
  Defines required variables, allowed divergences, and comparison
  rules across dev, staging, and production.
  Use when checking environment configuration parity.
---

## :clipboard: Required Variables

Every environment MUST define:

- `DATABASE_URL` — Database connection string
- `API_BASE_URL` — API endpoint base URL
- `LOG_LEVEL` — Logging verbosity
- `NODE_ENV` / `PYTHON_ENV` — Environment name

## :white_check_mark: Allowed Divergences

These variables MAY differ across environments:

- Connection strings (different hosts/databases)
- API URLs (different domains)
- Log levels (debug in dev, warn in prod)
- Feature flags (may vary per environment)

## :no_entry: Parity Rules

These MUST be identical across environments:

- Schema versions
- API contract versions
- Secret key names (values differ, names match)
- Service port numbers