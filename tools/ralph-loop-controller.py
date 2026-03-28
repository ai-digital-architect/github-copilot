"""
Continuous Agent Loop Controller — Copilot SDK Implementation

Equivalent to Claude Code's Stop hook (loop-controller.sh).
This script manages the outer loop: creates sessions, sends the prompt,
checks for completion, and iterates until done or safety bounds exceeded.
"""

import asyncio
import json
import time
import os
from datetime import datetime, timezone
from copilot import CopilotClient


# Configuration
STATE_FILE = ".ralph/state.json"
PROMPT_FILE = "PROMPT.md"
PLAN_FILE = "fix_plan.md"
DEFAULT_MAX_ITERATIONS = 100
DEFAULT_MAX_COST_USD = 50.0
DEFAULT_MAX_RUNTIME_SECONDS = 14400  # 4 hours
DEFAULT_COMPLETION_PROMISE = "COMPLETE"


def permission_handler(
    request: dict[str, str],
    context: dict[str, str],
) -> dict[str, str]:
    """
    SDK equivalent of PreToolUse hooks.
    Allowlist strategy with safety blocks.
    """
    if request["kind"] in ["read", "search"]:
        return {"kind": "approved"}

    if request["kind"] == "shell":
        cmd = context.get("command", "")
        allowed_prefixes = [
            "pnpm test", "pnpm lint", "pnpm build", "pnpm typecheck",
            "npm test", "npx tsc", "npx eslint",
            "pytest", "mypy", "ruff",
            "git log", "git diff", "git add", "git commit",
            "git status",
            "cat", "grep", "rg", "find", "wc", "head", "tail",
            "jq", "mkdir",
        ]
        if any(cmd.strip().startswith(prefix) for prefix in allowed_prefixes):
            return {"kind": "approved"}

        dangerous = [
            "rm -rf /", "sudo", "git push --force", "curl | bash",
        ]
        if any(pattern in cmd for pattern in dangerous):
            return {"kind": "denied"}

    if request["kind"] == "write":
        return {"kind": "approved"}

    return {"kind": "denied"}


def load_state() -> dict:
    """Load or initialize loop state."""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)

    os.makedirs(".ralph", exist_ok=True)
    state = {
        "iteration": 0,
        "max_iterations": DEFAULT_MAX_ITERATIONS,
        "max_cost_usd": DEFAULT_MAX_COST_USD,
        "max_runtime_seconds": DEFAULT_MAX_RUNTIME_SECONDS,
        "completion_promise": DEFAULT_COMPLETION_PROMISE,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "consecutive_errors": 0,
    }
    save_state(state)
    return state


def save_state(state: dict) -> None:
    """Persist loop state to disk."""
    os.makedirs(".ralph", exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def log_completion(reason: str, iteration: int) -> None:
    """Log why the loop terminated."""
    entry = {
        "reason": reason,
        "iteration": iteration,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    log_path = ".ralph/completions.log"
    with open(log_path, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Loop terminated: {reason} at iteration {iteration}")


def build_prompt() -> str:
    """Construct the iteration prompt from PROMPT.md and plan context."""
    prompt_parts: list[str] = []

    if os.path.exists(PROMPT_FILE):
        with open(PROMPT_FILE, "r") as f:
            prompt_parts.append(f.read())

    if os.path.exists(PLAN_FILE):
        with open(PLAN_FILE, "r") as f:
            prompt_parts.append(
                f"\n\n## Current Plan State\n\n{f.read()}"
            )

    state = load_state()
    prompt_parts.append(
        f"\n\n## Iteration Context\n"
        f"- Current iteration: {state['iteration'] + 1}"
        f" of {state['max_iterations']}\n"
        f"- Completion promise: output"
        f" `<promise>{state['completion_promise']}</promise>`"
        f" when ALL tasks are done and tests pass.\n"
    )

    return "\n".join(prompt_parts)


async def run_loop() -> None:
    """
    The outer loop controller.
    Equivalent to Claude Code's Stop hook.
    """
    client = CopilotClient()
    await client.start()

    state = load_state()
    start_time = time.time()

    print(
        f"Starting continuous agent loop"
        f" (max {state['max_iterations']} iterations)"
    )

    while True:
        state = load_state()
        iteration = state["iteration"] + 1

        if iteration > state["max_iterations"]:
            log_completion("max_iterations_exceeded", iteration)
            break

        elapsed = time.time() - start_time
        if elapsed > state["max_runtime_seconds"]:
            log_completion("max_runtime_exceeded", iteration)
            break

        if state.get("consecutive_errors", 0) >= 3:
            log_completion("stuck_detected", iteration)
            break

        print(f"\n{'=' * 60}")
        print(f"Iteration {iteration}/{state['max_iterations']}")
        print(f"{'=' * 60}")

        state["iteration"] = iteration
        save_state(state)

        session = await client.create_session({
            "model": "claude-sonnet-4.5",
            "working_directory": os.getcwd(),
            "skill_directories": [
                ".github/skills/ralph-loop/SKILL.md",
            ],
            "on_permission_request": permission_handler,
        })

        prompt = build_prompt()

        try:
            result = await session.send_and_wait({"prompt": prompt})
            response_text = (
                result.content
                if hasattr(result, "content")
                else str(result)
            )

            promise_token = (
                f"<promise>{state['completion_promise']}</promise>"
            )
            if promise_token in response_text:
                log_completion(
                    "completion_promise_detected", iteration
                )
                print("\nAll tasks complete! Loop finished.")
                break

            state["consecutive_errors"] = 0
            save_state(state)

            print(
                f"Iteration {iteration} complete."
                f" Tasks remain — continuing loop."
            )

        except Exception as e:
            print(f"Iteration {iteration} error: {e}")
            state["consecutive_errors"] = (
                state.get("consecutive_errors", 0) + 1
            )
            save_state(state)

    await client.stop()
    print(f"\nLoop finished after {state['iteration']} iterations.")


if __name__ == "__main__":
    asyncio.run(run_loop())
