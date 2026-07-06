# Repo Triage Agent — Live Demo (pre-built, no live-coding risk)

Matches the "Live Build" slide exactly: Plan -> Investigate -> Diagnose -> Draft.
This is fully built and testable ahead of time, so you can either:
- **Run it once beforehand**, save the transcript, and show that during the
  session (zero risk), or
- **Run it live** — it's the same script either way, just already working.

## Setup

```bash
pip install anthropic pytest
export ANTHROPIC_API_KEY=sk-ant-...
```

## What's in here

| File | Purpose |
|---|---|
| `sample_repo/utils.py` | A tiny module with one deliberate bug (off-by-one in `moving_average`). |
| `sample_repo/test_utils.py` | Tests that fail because of the bug. |
| `issue.md` | The GitHub issue describing the symptom, exactly as a user would report it. |
| `agent.py` | The agent itself: tools for `list_files`, `read_file`, `search_code`, `run_tests`, and `write_pr_description`. |

## Running it

```bash
python agent.py
```

Recommended: capture a transcript as a safety net before the session:

```bash
python agent.py | tee run_log.txt
```

You'll see it, live, step by step:
1. Read the issue
2. Run the tests to confirm the failure
3. Read `utils.py`
4. Diagnose the off-by-one bug
5. Re-run tests conceptually / apply the fix via `write_pr_description`
6. Run tests again to confirm they pass
7. Give a final summary

After a successful run:
- `sample_repo/utils.py` will be patched in place
- `DRAFT_PR.md` will contain the agent's PR title + description

## Resetting between runs

Since the agent patches `utils.py` in place, restore the bug before
re-running so the demo works again:

```bash
git checkout -- sample_repo/utils.py   # if this folder is a git repo
```

or just re-copy the original `utils.py` content back in (it's short —
see the "BUG" comment in the file for the original off-by-one line).

## Talking points

- Point out the tool calls printing live — that's the loop from the slide,
  literally happening.
- Ask: what would happen on a harder bug that needs several files? (It would
  just call `read_file`/`search_code` more times — the loop doesn't change.)
- If you want to show failure gracefully: lower `max_steps` in `agent.py`
  to something like `3` and re-run — it'll stop and "escalate to a human"
  instead of looping forever.
