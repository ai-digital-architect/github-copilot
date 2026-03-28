---
name: cicd-analysis
description: >
  Analyzes CI/CD pipeline configurations to extract deployment
  environments, promotion paths, quality gates, and rollback mechanisms.
  Trigger when asked to "analyze CI/CD", "review pipelines", or
  "extract deployment configuration".
---

## :rocket: CI/CD Pipeline Analysis

### Supported Platforms
- GitHub Actions (`.github/workflows/`)
- AWS CodeBuild (`buildspec.yml`)
- GitLab CI (`.gitlab-ci.yml`)
- Jenkins (`Jenkinsfile`)
- CircleCI (`.circleci/config.yml`)
- Azure DevOps (`azure-pipelines.yml`)
- ArgoCD (`argocd/`)

### Extraction Focus
- Deployment environments and promotion paths
- Quality gates (tests, scans, approvals)
- Artifact stores and deployment targets
- Rollback mechanisms
- Secret references (names only, never values)
