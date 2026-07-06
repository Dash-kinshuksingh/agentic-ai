"""
Repo Triage Agent — Agentic AI real-world example (dev-tool version)

Given a GitHub issue, the agent:
  1. Plans what to check
  2. Investigates: lists files, searches code, reads files, runs the test suite
  3. Diagnoses the root cause
  4. Drafts a fix and a PR description

This mirrors the "Live Build" slide exactly (Plan -> Investigate -> Diagnose
-> Draft) but is pre-built so there's no live-coding risk during the session.
You can run it ahead of time and show the transcript, or run it live —
either way it's a saved, working artifact.

Run:
    export ANTHROPIC_API_KEY=sk-ant-...
    python agent.py
"""

import json
import os
import subprocess
import anthropic

MODEL = "claude-sonnet-4-6"
REPO_DIR = os.path.join(os.path.dirname(__file__), "sample_repo")
ISSUE_PATH = os.path.join(os.path.dirname(__file__), "issue.md")

# --- tools ---------------------------------------------------------------


def list_files(_=None) -> list:
    return sorted(os.listdir(REPO_DIR))


def read_file(path: str) -> dict:
    full = os.path.join(REPO_DIR, path)
    if not os.path.abspath(full).startswith(os.path.abspath(REPO_DIR)):
        return {"error": "path outside repo not allowed"}
    if not os.path.exists(full):
        return {"error": f"{path} not found"}
    with open(full) as f:
        return {"path": path, "content": f.read()}


def search_code(query: str) -> dict:
    matches = []
    for fname in os.listdir(REPO_DIR):
        full = os.path.join(REPO_DIR, fname)
        if not os.path.isfile(full):
            continue
        with open(full) as f:
            for lineno, line in enumerate(f, start=1):
                if query.lower() in line.lower():
                    matches.append({"file": fname, "line": lineno, "text": line.strip()})
    return {"query": query, "matches": matches}


def run_tests(_=None) -> dict:
    result = subprocess.run(
        ["python3", "-m", "pytest", "-q"],
        cwd=REPO_DIR,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return {
        "returncode": result.returncode,
        "output": (result.stdout + result.stderr)[-2500:],  # keep it short
    }


def write_pr_description(title: str, body: str, file_path: str, patched_content: str) -> dict:
    """The agent's final action: apply the fix and record a PR description."""
    full = os.path.join(REPO_DIR, file_path)
    with open(full, "w") as f:
        f.write(patched_content)

    pr_path = os.path.join(os.path.dirname(__file__), "DRAFT_PR.md")
    with open(pr_path, "w") as f:
        f.write(f"# {title}\n\n{body}\n")

    return {"status": "patch applied", "file": file_path, "pr_description_saved_to": "DRAFT_PR.md"}


TOOLS = [
    {
        "name": "list_files",
        "description": "List all files in the repo.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "Read the full contents of a file in the repo, given its relative path.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "search_code",
        "description": "Search all files in the repo for a text query, returns matching lines.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run the repo's test suite with pytest and return the output.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "write_pr_description",
        "description": (
            "Apply your fix by writing the full corrected content of the file, and "
            "save a PR title + description. Call this once you're confident in the fix. "
            "You must pass the COMPLETE new file content, not a diff."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "body": {"type": "string"},
                "file_path": {"type": "string"},
                "patched_content": {"type": "string"},
            },
            "required": ["title", "body", "file_path", "patched_content"],
        },
    },
]

TOOL_FUNCTIONS = {
    "list_files": list_files,
    "read_file": lambda path: read_file(path),
    "search_code": lambda query: search_code(query),
    "run_tests": run_tests,
    "write_pr_description": lambda title, body, file_path, patched_content: write_pr_description(
        title, body, file_path, patched_content
    ),
}

SYSTEM_PROMPT = """You are a repo triage agent. Given a GitHub issue, you
investigate the codebase using your tools, find the root cause, verify it
by running the tests, and then fix it.

Always run the tests first to confirm the failure, read the relevant
source file(s), form a hypothesis, and re-run the tests after you believe
you understand the fix conceptually. Only call write_pr_description once
you are confident, passing the full corrected file content. After calling
write_pr_description, run_tests one more time to confirm the fix, then
give a short final text summary (no more tool calls) confirming it's
resolved."""


def run_agent(max_steps: int = 12) -> None:
    client = anthropic.Anthropic()

    with open(ISSUE_PATH) as f:
        issue_text = f.read()

    print("=" * 70)
    print("REPO TRIAGE AGENT")
    print("=" * 70)
    print(issue_text)
    print()

    messages = [{"role": "user", "content": f"Here is the issue to triage:\n\n{issue_text}"}]

    for step in range(1, max_steps + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"[step {step}] {block.text.strip()}\n")

        if response.stop_reason != "tool_use":
            print("-" * 70)
            print("DONE.")
            return

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            fn = TOOL_FUNCTIONS[block.name]
            result = fn(**block.input)
            preview = json.dumps(result)
            preview = preview if len(preview) < 300 else preview[:300] + "...(truncated)"
            print(f"[step {step}] tool call: {block.name}({block.input}) -> {preview}\n")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })
        messages.append({"role": "user", "content": tool_results})

    print("Stopped after max_steps — would escalate to a human engineer.")


if __name__ == "__main__":
    run_agent()
