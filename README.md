# AI Agent vs. Agentic AI — Live Demo

Two runnable scripts that handle the **same fake customer support ticket**
(a defective, still-in-warranty pair of headphones) two very different ways.
Run them side by side in the session right after the comparison slide.

## Setup (do this once, before the session)

```bash
pip install -r requirements.txt
copy .env.example .env    # Windows
# cp .env.example .env    # macOS / Linux
```

Edit `.env` and set the API key for whichever provider you have:

**Claude (Anthropic)** — set `ANTHROPIC_API_KEY`:

```env
ANTHROPIC_API_KEY=sk-ant-...
```

**GPT (OpenAI)** — set `OPENAI_API_KEY`:

```env
OPENAI_API_KEY=sk-...
```

If both keys are present, set `LLM_PROVIDER=anthropic` or `LLM_PROVIDER=openai`
to choose one. Optional model overrides: `ANTHROPIC_MODEL`, `OPENAI_MODEL`.

## Files

| File | What it is |
|---|---|
| `config.py` | Loads settings from `.env` and picks the LLM provider. |
| `llm.py` | Provider-agnostic client for Claude and GPT. |
| `mock_data.py` | Fake "backend": customers, orders, ticket history, refund tool. Both demos share this so it's an apples-to-apples comparison. |
| `simple_agent.py` | **AI Agent.** One model call classifies the ticket, then picks a canned template. No tools, no memory, no retries. |
| `agentic_agent.py` | **Agentic AI.** A loop: the model plans, calls tools (look up order, check refund policy, read history, issue refund), observes results, and keeps going until it sends a final, specific reply. |

## Running it live

```bash
python simple_agent.py
```
Shows: one classification call → a generic templated reply. Fast, but
doesn't know this order is 6 days old, still under warranty, or that a
refund is possible.

```bash
python agentic_agent.py
```
Shows: multiple steps printed live — the model calling `get_order`,
`check_refund_policy`, deciding to `issue_refund`, then writing a
specific final reply referencing the actual order and refund it just
issued.

## Talking points while it runs

- Point at the step-by-step tool calls printing in `agentic_agent.py` —
  that's the Plan → Act → Observe loop from the earlier slide, live.
- Ask the room: what would happen if the order were *outside* the refund
  window? (The agentic version would find that out via `check_refund_policy`
  and respond differently — try changing `delivered_days_ago` in
  `mock_data.py` to something like `45` and re-running to show it live.)
- Cost/latency tradeoff: `simple_agent.py` makes 1 call; `agentic_agent.py`
  typically makes 3-5. Worth it here because the outcome (a real refund,
  correctly gated on policy) is materially better — but it's not free.

## Optional live tweaks to try in front of the room

- Change `INCOMING_TICKET["message"]` in `mock_data.py` to a shipping
  question instead of a defect — watch both agents adapt (or not).
- Change `delivered_days_ago` to be past the return window and re-run
  `agentic_agent.py` to show it correctly refusing the refund instead of
  blindly issuing one.
