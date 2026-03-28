---
post_title: "Creating Custom Agents"
author1: "copilot-architecture"
post_slug: "creating-custom-agents"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["agents", "copilot", "development"]
ai_note: "AI-generated user guide"
summary: "Agent file structure, handoff vs sub-agent decisions, tool whitelists, and model selection."
post_date: "2025-07-17"
---

## :dart: Agent File Structure

Agent files live in `.github/agents/` with the `.agent.md` extension.
Each file has YAML frontmatter followed by body instructions.

### YAML Frontmatter Fields

```yaml
---
name: my-agent
description: "Short description of what this agent does"
tools:
  - agent
  - editFiles
  - search
agents:
  - sub-agent-name
model: claude-opus
handoffs:
  - target-agent-name
---
```

| Field | Required | Description |
|---|---|---|
| `name` | Yes | Unique agent identifier |
| `description` | Yes | What the agent does and when to invoke it |
| `tools` | Yes | Whitelisted tools the agent can use |
| `agents` | No | Sub-agents this agent can delegate to |
| `model` | No | Model override (defaults to workspace setting) |
| `handoffs` | No | Agents to hand off control to |

### Body Instructions

The body contains markdown instructions that define the agent's
behavior, constraints, and output format.

1. Start with a clear role statement
2. Define step-by-step procedures
3. Specify output format and validation rules
4. Include error handling instructions

## :arrows_counterclockwise: Handoff vs Sub-agent

Choose between handoffs and sub-agents based on the workflow
requirements.

### Decision Tree

1. **Does the next step require human approval?**
   - Yes :arrow_right: Use a **handoff**
   - No :arrow_right: Continue to step 2
2. **Is the delegated task fully automated?**
   - Yes :arrow_right: Use a **sub-agent**
   - No :arrow_right: Use a **handoff**
3. **Does the parent need to process the result?**
   - Yes :arrow_right: Use a **sub-agent** (returns result)
   - No :arrow_right: Use a **handoff** (transfers control)

### Comparison

| Aspect | Handoff | Sub-agent |
|---|---|---|
| Control flow | Transfers to target | Returns to parent |
| Human gating | Supported | Not supported |
| Result processing | Target handles | Parent handles |
| Use case | Review, approval | Automated delegation |

## :wrench: Tool Whitelist

The `tools` field is a **whitelist**, not a deny-list. Only listed
tools are available to the agent.

### Available Tools

| Tool | Purpose |
|---|---|
| `agent` | Invoke sub-agents |
| `editFiles` | Create and modify files |
| `terminalLastCommand` | Read last terminal output |
| `search` | Search workspace files |
| `codebase` | Semantic code search |
| `fetch` | Fetch web content |
| `usages` | Find symbol references |

### Example

```yaml
tools:
  - editFiles
  - search
  - codebase
```

1. List only the tools the agent actually needs
2. Fewer tools reduce the chance of unintended side effects
3. The `agent` tool is required if the agent delegates to sub-agents

## :robot: Model Selection

Choose the model based on the agent's role in the workflow.

| Role | Recommended Model | Reason |
|---|---|---|
| Orchestrator | Claude Opus | Complex reasoning, planning |
| Worker | Claude Sonnet / GPT-4.1 | Fast execution, lower cost |
| Critic | Different from generator | Independent evaluation |

1. Set orchestrators to the most capable model available
2. Use faster models for workers to reduce latency
3. Always use a **different** model for critics than for generators
   to avoid self-reinforcing bias

```yaml
# Orchestrator
model: claude-opus

# Worker
model: claude-sonnet
```

## :test_tube: Testing

Verify your agent works correctly before relying on it.

1. Invoke the agent in chat with `@agent-name`
2. Verify the agent responds and follows its instructions
3. Check that only whitelisted tools are used
4. Test sub-agent invocation if `agents` field is set
5. Confirm handoff transfers control to the correct target

```text
@my-agent Run a quick smoke test
```

### Verification Checklist

- [ ] Agent responds to `@agent-name` invocation
- [ ] Tools are restricted to whitelist
- [ ] Sub-agents are invoked correctly
- [ ] Output format matches specification
- [ ] Error handling works as expected

## :warning: Constraints

Be aware of the following limitations when creating agents.

1. **Character limit**: Agent file body must be under 30,000
   characters
2. **Sub-agent depth**: Only single-level depth is supported —
   sub-agents cannot invoke their own sub-agents
3. **Tools whitelist only**: You cannot deny specific tools; you
   must explicitly list allowed tools
4. **Name uniqueness**: Agent names must be unique across the
   `.github/agents/` directory

## Troubleshooting

### Agent not found

1. Verify the file is in `.github/agents/` with `.agent.md` extension
2. Check that the `name` field matches what you type after `@`
3. Ensure the YAML frontmatter is valid (no syntax errors)

### Tool access denied

1. Confirm the tool is listed in the `tools` whitelist
2. Check for typos in the tool name
3. Verify the tool is available in your environment

### Sub-agent not responding

1. Confirm the sub-agent file exists and is valid
2. Check that `agent` is in the parent's tools whitelist
3. Verify the sub-agent name in `agents` matches the file