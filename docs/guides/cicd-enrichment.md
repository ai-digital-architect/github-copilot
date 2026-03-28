---
post_title: "CI/CD Enrichment Guide"
author1: "copilot-architecture"
post_slug: "cicd-enrichment"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["cicd", "enrichment", "copilot"]
ai_note: "AI-generated user guide"
summary: "Running enrichment pipeline, three-specialist model, and understanding enrichment outputs."
post_date: "2025-07-17"
---

## :dart: When to Enrich

Run the enrichment pipeline **after** completing the base AWS
infrastructure analysis. Enrichment layers operational context
on top of the extracted architecture model:

- CI/CD pipeline configurations
- Runtime service connections
- Monitoring and observability coverage

## :rocket: Full Pipeline

1. Ensure the base analysis output exists in `output/`.
2. Open the Copilot chat panel.
3. Run `/enrich-infrastructure` to execute the full
   enrichment pipeline.
4. The pipeline invokes three specialists sequentially,
   then merges their results into the unified model.

## :mag: Single Repo

To enrich a single repository:

1. Run `/enrich-repo` and specify the target repository.
2. The enrichment runs all three specialists against that
   repo only.
3. Results are merged into the existing unified model.

## :clipboard: Three Specialists

### CICD Analyzer

- Scans pipeline configuration files (GitHub Actions,
  GitLab CI, Jenkins, etc.)
- Extracts deployment environments, promotion paths,
  quality gates, and rollback mechanisms

  ```yaml
  # Example detected pipeline stage
  deploy-production:
    needs: [test, build]
    environment: production
    if: github.ref == 'refs/heads/main'
  ```

### Runtime Mapper

- Discovers runtime service connections from container
  configs, environment variables, and application settings
- Maps which services communicate with which data stores
  and external APIs

### Monitoring Auditor

- Audits observability coverage: alarms, dashboards, SLOs,
  and on-call rotation
- Flags gaps where services lack monitoring or alerting

## :package: Output

The enrichment pipeline produces:

| Artifact | Format | Location |
|---|---|---|
| Enriched unified model | JSON | `output/enriched-model.json` |
| Updated architecture diagram | `.drawio` XML | `output/enriched-diagram.drawio` |
| Operational report | Markdown | `output/operational-report.md` |

## :bar_chart: Operational Review

1. Run `/operational-review` for a final assessment across
   all enriched data.
2. The review covers:
   - Deployment maturity scoring
   - Runtime dependency risk analysis
   - Monitoring coverage gaps
   - Prioritized recommendations

## :warning: Troubleshooting

### Common Issues

| Symptom | Cause | Fix |
|---|---|---|
| Missing CI configs | No pipeline files detected in the repository | Verify the repo contains `.github/workflows/`, `.gitlab-ci.yml`, or `Jenkinsfile` |
| No runtime connections found | Environment variables or container configs not present | Check that the repo has `docker-compose.yml`, `Dockerfile`, or application config files with connection strings |
| Enrichment JSON validation failures | Schema mismatch between base extraction and enrichment | Re-run the base analysis with `/analyze-aws-infra` first, then retry enrichment |
| Incomplete monitoring audit | No alarm or dashboard definitions in the repo | Confirm CloudWatch, Datadog, or equivalent monitoring configs exist in the Terraform files |
