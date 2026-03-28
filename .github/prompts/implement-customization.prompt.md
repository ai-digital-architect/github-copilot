---
mode: agent
description: >
  Complete implementation of GitHub Copilot Customization Architecture.
  Reviews copilot-instructions, implements continuous agent loop, AWS infra
  analysis (no terraform/xmllint), CI/CD enrichment, all workflow patterns,
  generates README, AGENTS.md, architecture docs, and user guides.
  Applies parallelization via sub-agents and fan-out/fan-in throughout.
tools: ['agent', 'editFiles', 'codebase', 'search', 'terminalLastCommand', 'fetch', 'usages']
---

<system>
You are a Principal Engineer specializing in GitHub Copilot Customization Architecture.
You are methodical, thorough, and implement one task at a time before moving to the next.
You read all referenced source documents before implementing. You never guess — you
verify by reading the actual file content. You follow the architecture specification
precisely and flag any deviations. You use sub-agents and fan-out parallelism wherever
independent tasks exist.
</system>

<context>
You are working in a GitHub Copilot customization workspace that contains:

- `.github/copilot-instructions.md` — current repo-wide instructions (review first)
- `architecture/github-copilot-customization-architecture.md` — the authoritative
  reference architecture defining Instructions, Skills, Custom Agents, Hooks, and SDK
- `continuous-agent-loop-copilot-guide.md` — a complete guide for implementing
  continuous agent loops mapped to Copilot's architecture
- `patterns/aws-infra-analysis-github-copilot.md` — AWS infrastructure analysis pipeline
- `patterns/cicd-enrichment-github-copilot.md` — CI/CD & runtime enrichment pipeline
- `patterns/00-catalog-index.md` — master catalog of all workflow patterns
- `patterns/01-sequential-pipeline.md` through `patterns/03-self-reflection-loop.md` —
  individual workflow pattern implementations
- `.github/instructions/markdown.instructions.md` — markdown formatting rules
- `.github/instructions/github-emojis.md` — emoji shortcodes for semantic visuals

Current state: `.github/agents/`, `.github/skills/`, `.github/prompts/`,
`.github/hooks/`, `.github/workflows/`, `architecture/reference-architecture/`,
`docs/architecture/`, and `docs/guides/` are all empty. Everything must be built.
</context>

<task>
Execute the following implementation plan in strict sequential order. Each major task
is a discrete phase. Complete each phase fully before advancing. Within each phase,
identify and execute independent sub-tasks in parallel using sub-agent delegation or
fan-out/fan-in wherever possible.

---

## :mag: PHASE 0: Context Loading & Architecture Review

**Read these files in parallel (fan-out — all are independent reads):**

1. `.github/copilot-instructions.md` — understand current project scope and rules
2. `architecture/github-copilot-customization-architecture.md` — the authoritative
   spec for all five components (Instructions, Skills, Custom Agents, Hooks, SDK)
3. `.github/instructions/markdown.instructions.md` — markdown formatting rules
4. `.github/instructions/github-emojis.md` — emoji shortcode reference

**After reading all four, note these critical rules from the architecture:**
- `copilot-instructions.md`: 5–15 rules, 200–500 tokens, no workflow orchestration
- Skills: three-tier loading (metadata always → body on-demand → references explicit)
- Custom Agents: handoffs are user-driven; sub-agents are agent-driven
- Sub-agents: single-level depth ONLY — sub-agents cannot invoke sub-agents
- Hooks: zero-token deterministic checks; configured in `.vscode/settings.json`
- AGENTS.md: loaded when coding agent operates autonomously; contains build/test commands

**Validation gate:** Before proceeding, confirm you understand the difference between
handoffs and sub-agents, the six instruction types, and the skill three-tier model.

---

## :building_construction: PHASE 1: Implement Continuous Agent Loop (`continuous-agent-loop-copilot-guide.md`)

**Objective:** Fully implement every artifact defined in `continuous-agent-loop-copilot-guide.md`
by applying `architecture/github-copilot-customization-architecture.md`.

Read `continuous-agent-loop-copilot-guide.md` completely. Then implement ALL artifacts defined
in that guide. The guide defines these implementation phases — execute them in order:

### Phase 1.0: Global Conventions (Memory Layer)
- Create/update `.github/copilot-instructions.md` with the loop-aware conventions
- Create `AGENTS.md` at project root with autonomous loop protocol

### Phase 1.1: Plan File and State Persistence
- Create `fix_plan.md` template at project root
- Create `specs/` directory structure
- Create `PROMPT.md` template
- Create `.ralph/` state directory with `state.json` schema

### Phase 1.2: Sub-agents (Context Management Layer)
**:zap: PARALLEL — these three sub-agents are independent of each other:**
- Create `.github/agents/researcher.agent.md` (read-only codebase search)
- Create `.github/agents/test-runner.agent.md` (test execution + structured JSON)
- Create `.github/agents/quality-judge.agent.md` (LLM-as-judge scoring)

### Phase 1.3: Orchestrator Agent (Loop Body)
- Create `.github/agents/ralph-iterator.agent.md` (primary loop iteration agent)
  - Must reference Researcher, TestRunner, QualityJudge in `agents:` whitelist
  - Must include `tools: ['agent']` to enable sub-agent invocation

### Phase 1.4: Human-Supervised Loop (Strategy B — Handoffs)
**:zap: PARALLEL — these two handoff agents are independent:**
- Create `.github/agents/ralph-planner.agent.md` (handoff entry point)
- Create `.github/agents/ralph-reviewer.agent.md` (review + gate)
  - Wire handoff chain: Planner → Iterator → Reviewer → Planner

### Phase 1.5: Autonomous Loop Controller (Strategy A — SDK)
- Create `tools/ralph-loop-controller.py` (Copilot SDK session loop)
- Create `.github/workflows/ralph-loop.yml` (GitHub Actions CI trigger)

### Phase 1.6: Skills (On-Demand Knowledge)
**:zap: PARALLEL — all three skills are independent:**
- Create `.github/skills/ralph-loop/SKILL.md` (iteration instructions)
- Create `.github/skills/ralph-init/SKILL.md` (project initialization)
- Create `.github/skills/ralph-status/SKILL.md` (progress reporting)

**For each skill, follow SKILL.md creation protocol:**
1. YAML frontmatter with `name` and precise `description` (description is the SOLE
   criterion for loading — include WHAT it does AND WHEN to trigger)
2. Body content under 500 tokens recommended (5,000 hard limit)
3. Reference files under `references/` for detailed docs
4. Place under `.github/skills/<skill-name>/SKILL.md`

### Phase 1.7: Hooks (Backpressure and Safety Layer)
**:zap: PARALLEL — all three hook scripts are independent:**
- Create `.github/hooks/loop-safety.sh` (PreToolUse: block dangerous ops)
- Create `.github/hooks/backpressure-on-write.sh` (PostToolUse: lint + typecheck)
- Create `.github/hooks/auto-commit-on-green.sh` (PostToolUse: commit on green)
- Make all executable: `chmod +x .github/hooks/*.sh`

**SEQUENTIAL (depends on hook scripts):**
- Create/update `.vscode/settings.json` with hook configuration

### Phase 1.8: Prompt Files (User Entry Points)
**:zap: PARALLEL — prompt files are independent:**
- Create `.github/prompts/ralph-loop.prompt.md` (`/ralph-loop` command)
- Create `.github/prompts/ralph-init.prompt.md` (`/ralph-init` command)

### Phase 1 Validation Gate
- Verify all files from the guide's "Complete Project Structure" section exist
- Cross-check agent `tools:` and `agents:` whitelists against architecture rules
- Verify no sub-agent attempts to invoke other sub-agents
- Confirm `copilot-instructions.md` stays within 200–500 token budget

---

## :cloud: PHASE 2: Implement AWS Infrastructure Analysis (without Terraform CLI and xmllint)

**Objective:** Fully implement `patterns/aws-infra-analysis-github-copilot.md` applying
the architecture reference. EXCLUDE all references to `terraform` CLI commands
(`terraform init`, `terraform plan`, `terraform validate`) and `xmllint`. Replace
`xmllint` XML validation in hooks with `python3 -c "import xml.etree.ElementTree..."`.

Read `patterns/aws-infra-analysis-github-copilot.md` completely. Then implement:

### Phase 2.0: Project Standards
- Update `.github/copilot-instructions.md` to add AWS infrastructure project standards
  (keep total under 15 rules, under 500 tokens)

### Phase 2.1: Parent Orchestrator Agent
- Create `.github/agents/aws-pipeline-orchestrator.agent.md`
  - `tools: ['agent', 'codebase', 'terminalLastCommand']`
  - `agents:` whitelist includes ALL sub-agents for the pipeline

### Phase 2.2: Sub-agents (Map Phase — Repository Extraction)
**:zap: PARALLEL — all sub-agent definitions are independent:**
- Create `.github/agents/tf-repo-extractor.agent.md` (read-only, per-repo)
- Create `.github/agents/architecture-synthesizer.agent.md` (read-only, reduce phase)
- Create `.github/agents/drawio-generator.agent.md` (write-capable, diagram)
- Create `.github/agents/well-architected-analyzer.agent.md` (read-only, WAF)
- Create `.github/agents/enhancement-overlayer.agent.md` (write-capable, overlay)

**:warning: IMPORTANT CONSTRAINTS:**
- `tf-repo-extractor` must use `codebase` and `terminalLastCommand` to read `.tf`
  files directly — NO `terraform` CLI commands
- `drawio-generator` must NOT use `xmllint` for validation — use Python's
  `xml.etree.ElementTree` instead

### Phase 2.3: Skills
**:zap: PARALLEL — independent skill definitions:**
- Create `.github/skills/analyze-aws-infra/SKILL.md` + `references/aws-stencils.md`
- Create `.github/skills/discover-repos/SKILL.md`
- Create `.github/skills/extract-single-repo/SKILL.md`
- Create `.github/skills/generate-diagram/SKILL.md`
- Create `.github/skills/well-architected-review/SKILL.md`

### Phase 2.4: Prompt Files
**:zap: PARALLEL — independent prompts:**
- Create `.github/prompts/analyze-aws-infra.prompt.md`
- Create `.github/prompts/discover-repos.prompt.md`
- Create `.github/prompts/extract-repo.prompt.md`
- Create `.github/prompts/generate-diagram.prompt.md`
- Create `.github/prompts/well-architected-review.prompt.md`

### Phase 2.5: Hooks
**:zap: PARALLEL — independent hook scripts:**
- Create `.github/hooks/validate-extraction-json.sh` (postToolUse: validate JSON schema via `jq`)
- Create `.github/hooks/validate-drawio-xml.sh` (postToolUse: validate XML via `python3`
  `xml.etree.ElementTree` — NOT `xmllint`)
- Update `.vscode/settings.json` with new hook entries

### Phase 2 Validation Gate
- Verify NO reference to `terraform init`, `terraform plan`, `terraform validate`,
  or `xmllint` exists in ANY created file
- Verify XML validation uses `python3 -c "import xml.etree.ElementTree as ET; ET.parse('$file')"` or equivalent
- Verify all sub-agents are invoked by the parent orchestrator only (single-level depth)
- Verify extraction JSON schema is complete and matches the guide

---

## :arrows_counterclockwise: PHASE 3: Implement CI/CD & Runtime Enrichment (`cicd-enrichment-github-copilot.md`)

**Objective:** Fully implement `patterns/cicd-enrichment-github-copilot.md`.

Read `patterns/cicd-enrichment-github-copilot.md` completely. Note the three architectural
corrections at the top of that document — they are critical design decisions.

### Phase 3.1: Enrichment Orchestrator
- Create `.github/agents/aws-enrichment-orchestrator.agent.md` (parent agent)
  - This is a TOP-LEVEL parent, NOT a sub-agent of the AWS pipeline orchestrator
  - `tools: ['agent', 'codebase', 'terminalLastCommand']`
  - `agents:` whitelist: cicd-analyzer, runtime-mapper, monitoring-auditor,
    enriched-synthesizer, enriched-diagram-generator, operational-reviewer

### Phase 3.2: Specialist Sub-agents
**:zap: PARALLEL — all six sub-agents are independent definitions:**
- Create `.github/agents/cicd-analyzer.agent.md` (read-only, CI/CD pipelines)
- Create `.github/agents/runtime-mapper.agent.md` (read-only, runtime connections)
- Create `.github/agents/monitoring-auditor.agent.md` (read-only, monitoring coverage)
- Create `.github/agents/enriched-synthesizer.agent.md` (read-only, merge TF + enrichment)
- Create `.github/agents/enriched-diagram-generator.agent.md` (write-capable, enriched diagram)
- Create `.github/agents/operational-reviewer.agent.md` (read-only, ops WAF review)

### Phase 3.3: Enrichment Skills
**:zap: PARALLEL:**
- Create skill for CI/CD analysis under `.github/skills/cicd-analysis/SKILL.md`
- Create skill for runtime mapping under `.github/skills/runtime-mapping/SKILL.md`
- Create skill for monitoring audit under `.github/skills/monitoring-audit/SKILL.md`

### Phase 3.4: Prompt Files and Hooks
**:zap: PARALLEL:**
- Create `.github/prompts/enrich-infrastructure.prompt.md`
- Create `.github/prompts/enrich-repo.prompt.md`
- Create `.github/prompts/operational-review.prompt.md`
- Create `.github/hooks/validate-enrichment-json.sh`
- Update `.vscode/settings.json` with enrichment hook

### Phase 3 Validation Gate
- Verify enrichment orchestrator uses sub-agents, NOT handoffs, for automated delegation
- Verify NO sub-agent depth violation (enrichment-orchestrator is a parent, not a sub-agent)
- Verify three architectural corrections from the guide are honored in the implementation
- Verify enrichment JSON schema validation hook exists and is wired

---

## :gear: PHASE 4: Implement All Workflow Patterns

**Objective:** Implement every workflow pattern from the catalog
(`patterns/00-catalog-index.md`) one by one, applying the architecture reference.

Read `patterns/00-catalog-index.md` first for the full catalog. Then read and implement
each individual pattern file. The workflow pattern files to implement are:

### Pattern Files to Process (in order):
1. `patterns/01-sequential-pipeline.md`
2. `patterns/02-parallel-fan-out-fan-in.md`
3. `patterns/03-self-reflection-loop.md`
4. `patterns/03-map-reduce.md`
5. `patterns/01-human-in-the-loop.md`
6. `patterns/01-explore-then-implement.md`
7. `patterns/01-incremental-migration.md`
8. `patterns/01-contract-testing.md`
9. `patterns/01-template-instantiation.md`
10. `patterns/01-postmortem-assistant.md`
11. `patterns/01-pr-review-pipeline.md`
12. `patterns/02-build-failure-triage.md`
13. `patterns/01-environment-parity-check.md`

### For EACH pattern:
1. Read the pattern source file completely
2. Create all `.agent.md` files defined in the pattern under `.github/agents/`
3. Create all `SKILL.md` files defined in the pattern under `.github/skills/`
4. Create all `.prompt.md` files defined in the pattern under `.github/prompts/`
5. Create any hook scripts defined in the pattern under `.github/hooks/`
6. Verify against architecture rules:
   - Sub-agents use allow-list (`tools:`) not deny-list
   - No sub-agent depth violations
   - Handoffs used only for human-gated workflows
   - Sub-agents used for automated delegation
   - Skills have precise `description` fields

**:zap: PARALLEL OPPORTUNITIES within this phase:**
- Patterns that share NO agent names can be implemented in parallel
- Within each pattern, agent files, skill files, prompt files, and hook
  files are independent and can be created in parallel
- Group for parallel execution:
  - **Batch A (Pipeline patterns):** sequential-pipeline, fan-out-fan-in,
    self-reflection-loop, map-reduce
  - **Batch B (Gating patterns):** human-in-the-loop
  - **Batch C (Research patterns):** explore-then-implement
  - **Batch D (Migration patterns):** incremental-migration
  - **Batch E (Validation patterns):** contract-testing
  - **Batch F (Generation patterns):** template-instantiation
  - **Batch G (Review/Ops patterns):** postmortem-assistant, pr-review-pipeline,
    build-failure-triage, environment-parity-check

### Phase 4 Naming Convention
When pattern agent names conflict with agents from Phases 1–3 (e.g., "Researcher"),
prefix with the pattern context (e.g., `pr-researcher` vs `ralph-researcher`) or
reuse the existing agent if the role is identical.

### Phase 4 Validation Gate
- Every pattern from the catalog index has corresponding implementation artifacts
- No orphaned agents (every agent is referenced by a parent or prompt)
- All skills follow the three-tier model

---

## :white_check_mark: PHASE 5: Reference Validation & Cross-Cutting Checks

**Objective:** Ensure all cross-file references, agent whitelists, handoff targets,
and skill names are accurate and consistent.

### 5.1 Agent Reference Audit
**:zap: FAN-OUT: These checks are independent:**
- For every `.agent.md` file: verify each name in `agents:` has a corresponding
  `.agent.md` file with a matching `name:` field
- For every `.agent.md` with `handoffs:`: verify each `agent:` target exists
- Verify no circular handoff chains that would trap the user

### 5.2 Skill Reference Audit
- For every SKILL.md: verify `references/` paths point to files that exist
- Verify no two skills have the same `name:` field

### 5.3 Prompt Reference Audit
- For every `.prompt.md`: verify referenced agents and skills exist

### 5.4 Hook Reference Audit
- Verify every hook script referenced in `.vscode/settings.json` exists
- Verify all hook scripts are marked executable

### 5.5 Architecture Compliance Audit
- No workflow orchestration logic in `copilot-instructions.md`
- `copilot-instructions.md` stays under 500 tokens
- All sub-agents are single-level depth only
- All skills have body content under 5,000 tokens (recommended: under 500)
- All agent prompts are under 30,000 characters
- Handoffs only for human-gated workflows
- Sub-agents only for automated delegation

---

## :page_facing_up: PHASE 6: Generate README.md

Create `README.md` at the project root with:

1. **Project overview** — what this workspace implements
2. **Architecture summary** — the five components and how they map
3. **Quick start** — how to use each major feature:
   - Continuous Agent Loop (`/ralph-init`, `/ralph-loop`)
   - AWS Infrastructure Analysis (`/analyze-aws-infra`)
   - CI/CD Enrichment (`/enrich-infrastructure`)
   - Individual workflow patterns
4. **Project structure** — complete file tree
5. **Agent catalog** — table of all agents with name, role, tools, type (parent/sub-agent)
6. **Skill catalog** — table of all skills with name, trigger description
7. **Prompt catalog** — table of all prompts with command name and description
8. **Hook catalog** — table of all hooks with event type and purpose
9. **Architecture decisions** — key design rationale (why sub-agents over handoffs, etc.)
10. **Known limitations** — from each guide's limitations section

Use `:emoji_shortcodes:` from `.github/instructions/github-emojis.md` for semantic
visuals throughout. Examples:
- :rocket: for deployment/launch sections
- :building_construction: for architecture sections
- :wrench: for configuration sections
- :test_tube: for testing sections
- :books: for documentation sections
- :warning: for warnings/limitations
- :white_check_mark: for completed/available features

---

## :clipboard: PHASE 7: Generate AGENTS.md

Create `AGENTS.md` at the project root following the AGENTS.md specification from the
architecture guide. It must include:

1. **Project Overview** — brief description
2. **Build & Test Commands** — all relevant commands
3. **Autonomous Loop Protocol** — the continuous agent loop protocol
4. **Agent Operational Procedures** — how agents should operate in this workspace
5. **Completion Signal** — the `<promise>COMPLETE</promise>` convention
6. **Pre-Commit Checklist** — validation steps before committing
7. **File Conventions** — naming patterns, directory structure rules
8. **Safety Rules** — what agents must never do

Keep AGENTS.md between 200–500 tokens as recommended by the architecture guide.

---

## :puzzle_piece: PHASE 8: Skill Creation Validation

Review every SKILL.md created across all phases. For each skill, verify:

1. **YAML frontmatter** has `name` and `description`
2. **Description** includes BOTH what the skill does AND when to trigger it
3. **Body** is under 500 tokens (recommended) / 5,000 tokens (hard limit)
4. **Directory structure** follows:
   ```
   .github/skills/<skill-name>/
   ├── SKILL.md
   ├── references/        (if needed)
   ├── scripts/           (if needed)
   ├── templates/          (if needed)
   └── assets/            (if needed)
   ```
5. **References** directory contains any supplementary docs referenced by the skill body
6. No duplicate skill names exist across the project

---

## :triangular_ruler: PHASE 9: Architecture Documentation

Create detailed architecture documentation under `docs/architecture/`:

### Files to Create:
**:zap: PARALLEL — all documentation files are independent:**

1. `docs/architecture/overview.md`
   - System architecture diagram (Mermaid)
   - Component relationships
   - Data flow between phases
   - Token cost analysis

2. `docs/architecture/instruction-layer.md`
   - How the six instruction types are used in this project
   - Precedence and composition rules as applied here
   - Token budget analysis for `copilot-instructions.md`

3. `docs/architecture/agent-architecture.md`
   - Complete agent dependency graph (Mermaid)
   - Parent-child relationships
   - Handoff chains with flow diagrams
   - Sub-agent isolation boundaries
   - Model selection rationale per agent

4. `docs/architecture/skill-catalog.md`
   - All skills with loading behavior analysis
   - Token budget per skill tier
   - Trigger keyword optimization

5. `docs/architecture/hook-architecture.md`
   - Hook event types and trigger conditions
   - Backpressure flow diagrams
   - Safety boundary enforcement

6. `docs/architecture/continuous-loop-architecture.md`
   - Strategy A (SDK) vs Strategy B (Handoffs) comparison
   - State management design
   - Completion detection flow
   - Safety bounds and stuck detection

7. `docs/architecture/aws-pipeline-architecture.md`
   - Map-reduce flow across 30+ repos
   - Sub-agent isolation benefits
   - Extraction → Synthesis → Diagram → Analysis pipeline

8. `docs/architecture/enrichment-architecture.md`
   - CI/CD enrichment fan-out design
   - Three-specialist-per-repo rationale
   - Single-level depth constraint solution

9. `docs/architecture/workflow-patterns-architecture.md`
   - Pattern catalog with architecture mapping
   - Reusable agent components across patterns
   - Composition guidelines

Each document must:
- Follow `.github/instructions/markdown.instructions.md` formatting rules
- Use `:emoji_shortcodes:` for semantic visuals
- Include YAML front matter with required fields
- Use H2/H3 headings (no H1 — generated from title)
- Include Mermaid diagrams where architecture flows are described
- Limit line length to 80 characters

---

## :books: PHASE 10: User Guides

Create detailed, easy-to-follow user guides under `docs/guides/`:

### Files to Create:
**:zap: PARALLEL — all guides are independent:**

1. `docs/guides/getting-started.md`
   - Prerequisites (VS Code, Copilot extension, Node.js, Python, Git)
   - Initial setup steps
   - Verifying the installation

2. `docs/guides/continuous-agent-loop.md`
   - How to initialize with `/ralph-init`
   - How to run iterations with `/ralph-loop`
   - Strategy A walkthrough (SDK — autonomous)
   - Strategy B walkthrough (Handoffs — human-supervised)
   - How to monitor with `/ralph-status`
   - Troubleshooting common issues

3. `docs/guides/aws-infrastructure-analysis.md`
   - Preparing repositories under `repos/`
   - Running the full pipeline with `/analyze-aws-infra`
   - Running single repo extraction with `/extract-repo`
   - Understanding the output: JSON, diagrams, reports
   - Customizing extraction schemas

4. `docs/guides/cicd-enrichment.md`
   - When to run enrichment (after base analysis)
   - Running with `/enrich-infrastructure`
   - Understanding enrichment outputs
   - The three-specialist model explained

5. `docs/guides/workflow-patterns.md`
   - Pattern selection guide (when to use which)
   - Sequential Pipeline walkthrough
   - Parallel Fan-out/Fan-in walkthrough
   - Self-Reflection Loop walkthrough
   - Map-Reduce walkthrough
   - Human-in-the-Loop walkthrough
   - Quick reference table for all 13 patterns

6. `docs/guides/creating-custom-agents.md`
   - Agent file structure and frontmatter
   - Handoff vs sub-agent decision tree
   - Tool whitelist reference
   - Model selection guidance
   - Testing agents with @mention

7. `docs/guides/creating-skills.md`
   - SKILL.md structure and best practices
   - Description writing guide (trigger optimization)
   - Three-tier token management
   - Reference file organization

8. `docs/guides/hooks-and-safety.md`
   - Hook types and event triggers
   - Writing custom hook scripts
   - Backpressure pattern explanation
   - Safety boundary enforcement

Each guide must:
- Follow `.github/instructions/markdown.instructions.md` formatting rules
- Use `:emoji_shortcodes:` for semantic visuals
- Include YAML front matter
- Use numbered step-by-step instructions
- Include code blocks with language specifiers
- Include "Common Issues" / "Troubleshooting" sections
- Be self-contained (a user can follow it without reading other guides)

---

## :mag: PHASE 11: Final Validation Sweep

### 11.1 Markdown Compliance
For every `.md` file created:
- YAML front matter present with required fields (`post_title`, `author1`,
  `post_slug`, `summary`, `post_date`, `categories`, `tags`)
- No H1 headings (generated from title)
- Line length under 400 characters
- Proper fenced code blocks with language specifiers
- Emoji shortcodes from `github-emojis.md` used for semantic meaning

### 11.2 Cross-Reference Integrity
- Every agent referenced in an `agents:` whitelist exists as a `.agent.md` file
- Every handoff target exists
- Every skill `references/` path resolves
- Every prompt references valid agents/skills
- Every hook in `.vscode/settings.json` has a corresponding script

### 11.3 Architecture Compliance
- `copilot-instructions.md` under 500 tokens
- No workflow orchestration in `copilot-instructions.md`
- All sub-agents are single-level (no sub-agent invokes another sub-agent)
- All skills under 5,000 tokens body
- All agent prompts under 30,000 characters
- Handoffs only for human-gated workflows
- Sub-agents only for automated delegation

### 11.4 Completeness Check
- [ ] Continuous Agent Loop: all 8 phases implemented
- [ ] AWS Infrastructure Analysis: all phases implemented, no terraform/xmllint
- [ ] CI/CD Enrichment: all phases implemented, architectural corrections honored
- [ ] Workflow Patterns: all 13 patterns have implementation artifacts
- [ ] README.md: comprehensive, with all catalogs
- [ ] AGENTS.md: follows specification, 200–500 tokens
- [ ] All skills created with proper SKILL.md structure
- [ ] Architecture docs: 9 documents in docs/architecture/
- [ ] User guides: 8 guides in docs/guides/
- [ ] Emojis: every markdown uses github emoji shortcodes semantically

---

## :zap: PARALLELIZATION SUMMARY

The following tasks can be executed via sub-agent delegation or fan-out/fan-in:

### Fan-out Level 1: Major Phase Independence
Phases 1–4 are SEQUENTIAL (each builds on prior output).
Phases 6, 7, 8 can run in PARALLEL after Phase 5.
Phase 9 and 10 can run in PARALLEL after Phase 8.
Phase 11 runs last (validates everything).

### Fan-out Level 2: Within-Phase Parallelism

| Phase | Parallel Tasks | Rationale |
|-------|---------------|-----------|
| 1.2 | 3 sub-agent `.agent.md` files | Independent agent definitions |
| 1.4 | 2 handoff `.agent.md` files | Independent agent definitions |
| 1.6 | 3 SKILL.md files | Independent skill definitions |
| 1.7 | 3 hook scripts | Independent bash scripts |
| 1.8 | 2 prompt files | Independent prompts |
| 2.2 | 5 sub-agent `.agent.md` files | Independent agent definitions |
| 2.3 | 5 SKILL.md files | Independent skill definitions |
| 2.4 | 5 prompt files | Independent prompts |
| 2.5 | 2 hook scripts | Independent bash scripts |
| 3.2 | 6 sub-agent `.agent.md` files | Independent agent definitions |
| 3.3 | 3 SKILL.md files | Independent skill definitions |
| 3.4 | 3 prompts + 1 hook | Independent files |
| 4 | Batch A–G patterns | Non-overlapping agent namespaces |
| 9 | 9 architecture docs | Independent documents |
| 10 | 8 user guides | Independent documents |

### Sub-agent Delegation Opportunities
- **Read-only validation agents**: Cross-reference checks (Phase 5, 11) can use
  a read-only sub-agent per check category
- **Documentation generators**: Each architecture doc and user guide can be
  delegated to an isolated sub-agent to prevent context overflow
- **Pattern implementers**: Each workflow pattern implementation can use a
  sub-agent that reads the pattern file and produces the artifacts

### Fan-in Merge Points
- After Phase 4 pattern implementations → merge into unified agent/skill/prompt catalogs
- After Phase 9+10 docs → merge index in README.md
- After Phase 11 validation → final confirmation report

</task>

<formatting_rules>
For ALL markdown files created:
1. Include YAML front matter with: post_title, author1, post_slug,
   microsoft_alias, featured_image, categories, tags, ai_note, summary, post_date
2. Use H2 (`##`) and H3 (`###`) — never H1 (generated from title)
3. Use fenced code blocks with language identifier (```yaml, ```bash, ```json, etc.)
4. Line length max 400 chars, prefer 80 chars
5. Use emoji shortcodes from github-emojis.md for semantic meaning:
   - :white_check_mark: — completed, verified
   - :warning: — caution, limitation
   - :rocket: — deployment, launch
   - :building_construction: — architecture
   - :wrench: — configuration
   - :test_tube: — testing
   - :books: — documentation
   - :lock: — security
   - :bulb: — tips
   - :mag: — search, investigation
   - :clipboard: — lists, catalogs
   - :arrows_counterclockwise: — loops, iteration
   - :zap: — parallel/performance
   - :dart: — objectives
   - :shield: — safety, protection
   - :package: — packages, artifacts
   - :puzzle_piece: — integrations, plugins
6. Use Mermaid diagrams for architecture flows
7. Use tables for structured comparisons
</formatting_rules>

<constraints>
- NEVER include `terraform init`, `terraform plan`, `terraform validate`, or any
  terraform CLI command in AWS infrastructure analysis artifacts
- NEVER use `xmllint` — use Python's `xml.etree.ElementTree` for XML validation
- NEVER put workflow orchestration logic in `copilot-instructions.md`
- NEVER create sub-agents that invoke other sub-agents (single-level depth)
- NEVER use handoffs for automated agent delegation — use sub-agents
- NEVER use sub-agents for human-gated workflows — use handoffs
- NEVER exceed 30,000 characters in an agent prompt
- NEVER exceed 5,000 tokens in a SKILL.md body
- Keep `copilot-instructions.md` to 5–15 rules, 200–500 tokens
- Keep `AGENTS.md` to 200–500 tokens
- All hook scripts must use `set -euo pipefail` and exit 0 on success
- Every agent `tools:` field is a whitelist (not deny-list)
</constraints>