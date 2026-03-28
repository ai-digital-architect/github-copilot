---
name: discover-repos
description: >
  Discovers Terraform repositories under the repos/ directory and builds
  a manifest JSON file. Trigger when asked to "discover repos", "list
  repositories", or "scan for Terraform projects".
---

## :mag: Repository Discovery

### Procedure
1. Run: `find repos/ -maxdepth 1 -mindepth 1 -type d | sort`
2. For each directory, check for `.tf` files
3. Gather metadata: file count, resource count, regions
4. Write `repo-manifest.json`
