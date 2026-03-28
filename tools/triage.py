#!/usr/bin/env python3
"""Build failure triage script using Copilot SDK.

Reads CI failure logs and invokes the Build Triager agent
to diagnose root cause and propose fixes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def load_failure_logs(log_dir: str) -> str:
    """Load and concatenate failure log files."""
    log_path = Path(log_dir)
    if not log_path.is_dir():
        print(f"Error: {log_dir} is not a directory", file=sys.stderr)
        sys.exit(1)

    logs: list[str] = []
    for log_file in sorted(log_path.glob("**/*.txt")):
        content = log_file.read_text(encoding="utf-8", errors="replace")
        logs.append(f"--- {log_file.name} ---\n{content}")

    if not logs:
        print("No log files found", file=sys.stderr)
        sys.exit(1)

    return "\n\n".join(logs)


def run_triage(log_dir: str) -> None:
    """Run triage analysis on failure logs."""
    logs = load_failure_logs(log_dir)

    triage_prompt = f"""Triage this CI build failure.

Failure logs:
{logs}

Follow the Build Triager agent instructions:
1. Parse the failure log for error messages
2. Classify error type (compile, test, lint, deploy)
3. Identify failing file and line number
4. Propose fix with confidence level (high/medium/low)
"""

    result = {
        "prompt": triage_prompt,
        "log_lines": len(logs.splitlines()),
        "status": "ready_for_agent",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            f"Usage: {sys.argv[0]} <log-directory>",
            file=sys.stderr,
        )
        sys.exit(1)

    run_triage(sys.argv[1])
