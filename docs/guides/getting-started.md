---
post_title: "Getting Started"
author1: "copilot-architecture"
post_slug: "getting-started"
microsoft_alias: "copilot"
featured_image: ""
categories: ["guides"]
tags: ["setup", "copilot", "quickstart"]
ai_note: "AI-generated user guide"
summary: "Prerequisites, initial setup, and installation verification for the Copilot customization workspace."
post_date: "2025-07-17"
---

## :dart: Prerequisites

Before setting up the Copilot customization workspace, ensure you
have the following installed:

- **VS Code 1.99+** — download from
  [code.visualstudio.com](https://code.visualstudio.com)
- **GitHub Copilot extension** — install from the VS Code
  Extensions marketplace
- **Node.js 20+** — verify with `node --version`
- **Python 3.12+** — verify with `python3 --version`
- **pnpm** — install via `npm install -g pnpm`
- **Git** — verify with `git --version`

## :wrench: Setup Steps

1. **Clone the repository**

   ```bash
   git clone <REPO_URL>
   cd <PROJECT_ROOT>
   ```

2. **Install Node.js dependencies**

   ```bash
   pnpm install
   ```

3. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Verify VS Code settings**

   Open `.vscode/settings.json` and confirm that Copilot hooks
   are configured:

   ```json
   {
     "github.copilot.chat.codeGeneration.useInstructionFiles": true
   }
   ```

## :white_check_mark: Verification

1. Open the workspace in VS Code.
2. Confirm the **Copilot icon** appears in the status bar and
   shows an active connection.
3. Open the chat panel and run the `/ralph-init` prompt — it
   should scaffold a `fix_plan.md` file and state directories.
4. Type `@researcher` in the chat panel and confirm the custom
   agent responds.

## :warning: Troubleshooting

### Common Issues

| Symptom | Cause | Fix |
|---|---|---|
| Copilot extension not found | Extension not installed or outdated VS Code | Update VS Code to 1.99+ and install the extension from the marketplace |
| Hooks not loading | `useInstructionFiles` not enabled | Set `github.copilot.chat.codeGeneration.useInstructionFiles` to `true` in `.vscode/settings.json` |
| Agents not appearing | Agent files missing or malformed frontmatter | Verify `.github/agents/*.agent.md` files exist and have valid YAML frontmatter |
| Python not found | Python 3.12+ not on PATH | Install Python 3.12+ and ensure `python3` is available in your shell PATH |
| `pnpm: command not found` | pnpm not installed globally | Run `npm install -g pnpm` and restart your terminal |
