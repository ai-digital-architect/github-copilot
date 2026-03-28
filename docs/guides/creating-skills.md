---
post_title: "Creating Skills"
author1: "copilot-architecture"
post_slug: "creating-skills"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["skills", "copilot", "development"]
ai_note: "AI-generated user guide"
summary: "SKILL.md structure, description writing, three-tier tokens, and reference organization."
post_date: "2025-07-17"
---

## :dart: SKILL.md Structure

Skills live in `.github/skills/<skill-name>/` directories.
Each skill directory must contain a `SKILL.md` file.

### Directory Layout

```text
.github/skills/
  my-skill/
    SKILL.md
    references/
      supplementary-doc.md
    templates/
      scaffold-template.ts
    scripts/
      automation.sh
```

### YAML Frontmatter

```yaml
---
name: my-skill
description: >
  Does X when triggered by Y. Use when asked to "keyword1",
  "keyword2", or "keyword3".
---
```

| Field | Required | Description |
|---|---|---|
| `name` | Yes | Unique skill identifier |
| `description` | Yes | What the skill does and trigger keywords |

### Body Content

The body of `SKILL.md` contains the skill's instructions,
procedures, and output format.

1. Define what the skill does in the opening paragraph
2. List step-by-step procedures
3. Specify output format and validation rules
4. Include examples where helpful

## :pencil2: Description Writing

The description field determines when the skill triggers. Write
it to include **both** what the skill does and when to use it.

### Guidelines

1. Start with what the skill does (action + domain)
2. Add trigger phrases using natural language keywords
3. Match keywords to how users actually phrase requests
4. Keep the description under 200 characters

### Good Example

```yaml
description: >
  Analyzes CI/CD pipeline configurations to extract deployment
  environments. Trigger when asked to "analyze CI/CD", "review
  pipelines", or "extract deployment configuration".
```

### Bad Example

```yaml
description: "CI/CD skill"
```

This description is too vague — it will not trigger reliably
because it lacks action verbs and user-facing keywords.

## :level_slider: Three-tier Loading

Skills use a three-tier loading model to minimize token usage.

### Tier 1: Metadata (~50 tokens)

- Always loaded into context
- Includes `name` and `description` from frontmatter
- Used for skill selection and matching

### Tier 2: Body (on-demand)

- Loaded when the skill is triggered
- Recommended: under 500 tokens
- Hard limit: 5,000 tokens
- Contains procedures, rules, and output format

### Tier 3: References (explicit)

- Loaded only when explicitly referenced in the body
- Lives in the `references/` subdirectory
- No token limit, but keep files focused

### Token Budget

| Tier | When Loaded | Budget |
|---|---|---|
| Tier 1 | Always | ~50 tokens |
| Tier 2 | On trigger | < 500 recommended, 5000 max |
| Tier 3 | On reference | No limit |

1. Keep Tier 2 lean — move supplementary content to Tier 3
2. Use explicit `read_file` instructions in the body for Tier 3
3. Monitor total token usage across triggered skills

## :file_folder: Reference Organization

Organize supplementary materials in subdirectories within the
skill folder.

### Subdirectory Conventions

| Directory | Purpose |
|---|---|
| `references/` | Supplementary documentation, data files |
| `templates/` | Scaffold and boilerplate templates |
| `scripts/` | Automation scripts and tooling |

### Referencing Files

In the `SKILL.md` body, reference files with explicit paths:

```markdown
Read the template from `references/api-template.yaml`
before generating the API scaffold.
```

1. Use relative paths from the skill directory
2. Keep reference files focused on a single topic
3. Document the purpose of each reference file

## :test_tube: Testing

Verify that your skill triggers correctly and loads as expected.

1. Use trigger keywords in chat and confirm the skill activates
2. Check that the body content loads without errors
3. Verify referenced files are accessible
4. Test with variations of trigger phrases

### Verification Steps

```text
# Should trigger the skill
"analyze CI/CD pipelines"
"review my deployment config"

# Should NOT trigger the skill
"write a function"
"fix this bug"
```

1. Test positive triggers (should activate)
2. Test negative triggers (should not activate)
3. Confirm output matches expected format

## :warning: Common Issues

### Skill not triggering

1. Check that the `description` contains relevant keywords
2. Verify the directory name matches the `name` field
3. Ensure `SKILL.md` exists in the correct location
4. Test with exact trigger phrases from the description

### Body too large

1. Move supplementary content to `references/`
2. Reduce inline examples to essential cases
3. Check token count stays under 5,000

### Missing references

1. Verify file paths are correct and relative
2. Check that referenced files exist in the skill directory
3. Ensure file permissions allow reading

## Troubleshooting

### Skill loads but produces wrong output

1. Review the body instructions for ambiguous language
2. Add more specific constraints and validation rules
3. Include example outputs to guide the model

### Multiple skills triggering

1. Make descriptions more specific to reduce overlap
2. Use distinct trigger keywords for each skill
3. Add negative keywords (e.g., "Do NOT use for X")

### Slow skill loading

1. Reduce Tier 2 body size
2. Minimize the number of Tier 3 references loaded
3. Split large skills into focused sub-skills