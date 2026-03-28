---
name: runtime-mapping
description: >
  Discovers runtime service connections from container configs,
  environment variables, and application settings. Trigger when asked
  to "map runtime connections", "discover service dependencies", or
  "analyze runtime config".
---

## :electric_plug: Runtime Connection Mapping

### Sources to Scan
- ECS task definitions (`taskdef.json`)
- Docker Compose files
- Dockerfiles
- Environment variable templates
- Application config files
- Kubernetes manifests

### Connection Types
- Database (PostgreSQL, MySQL)
- Cache (Redis, Memcached)
- Message queue (SQS, SNS)
- Object storage (S3)
- API endpoints (HTTP/HTTPS)
