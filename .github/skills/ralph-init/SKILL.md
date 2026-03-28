---
name: ralph-init
description: >
  Initializes a project for continuous agent loop development. Creates
  the plan file, spec directory, state tracking directory, and initial
  git commit. Trigger when asked to "init ralph", "set up the loop",
  or "prepare for autonomous development".
---

## :rocket: Initialize Continuous Agent Loop

### 1. Create PROMPT.md

Write a clear task description based on user input. Include:
- Project goal (2-3 sentences)
- Key requirements as a numbered list
- Quality criteria
- Completion promise format: `<promise>COMPLETE</promise>`

### 2. Create fix_plan.md

Break the project into small, independently implementable tasks.
Format:

```markdown
## Phase 1: [Name] (Priority: Critical)
- [ ] Task 1: [description]
- [ ] Task 2: [description]
## Phase 2: [Name] (Priority: High)
...
```

### 3. Create specs/ directory

For complex features, write one spec file per feature.
Each spec: purpose, API surface, edge cases, test criteria.

### 4. Create .ralph/ state directory

```bash
mkdir -p .ralph
```

### 5. Initial git commit

```bash
git add -A && git commit -m "ralph: initialize continuous agent loop"
```