"""
DEMO 2 of 2 — "Agentic AI"

Pattern:  ticket -> loop { plan -> call a tool -> observe result } -> act -> reply

- Multiple model calls, chosen dynamically by the model itself.
- Real tools: it can look up the order, check the refund policy, read
  ticket history, and even issue a refund.
- Keeps looping (planning -> acting -> observing) until it decides the
  ticket is actually resolved.
- Slower and more expensive than the simple agent, but the outcome is
  specific to this customer's actual situation.

Run:
    copy .env.example to .env and set your API key
    python agentic_agent.py
"""

from mock_data import (
    INCOMING_TICKET,
    get_order,
    get_customer_ticket_history,
    check_refund_policy,
    issue_refund,
)
from llm import create_llm_client

# --- tool definitions given to the model --------------------------------

TOOLS = [
    {
        "name": "get_order",
        "description": "Look up an order by its order_id.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "get_customer_ticket_history",
        "description": "Get a customer's past support tickets by customer_id.",
        "input_schema": {
            "type": "object",
            "properties": {"customer_id": {"type": "string"}},
            "required": ["customer_id"],
        },
    },
    {
        "name": "check_refund_policy",
        "description": "Check whether an order is still eligible for a refund.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "issue_refund",
        "description": "Issue a refund for an order. Only call this after confirming eligibility.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "amount": {"type": "number"},
                "reason": {"type": "string"},
            },
            "required": ["order_id", "amount", "reason"],
        },
    },
]

# Maps tool name -> the real Python function that executes it
TOOL_FUNCTIONS = {
    "get_order": lambda order_id: get_order(order_id),
    "get_customer_ticket_history": lambda customer_id: get_customer_ticket_history(customer_id),
    "check_refund_policy": lambda order_id: check_refund_policy(order_id),
    "issue_refund": lambda order_id, amount, reason: issue_refund(order_id, amount, reason),
}

SYSTEM_PROMPT = """You are a customer support agent for an electronics
retailer. You have tools to look up orders, check refund eligibility,
read a customer's ticket history, and issue refunds.

Investigate the ticket using your tools before responding. If the
product is defective and the order is within the refund window, issue
an appropriate refund yourself rather than just telling the customer
what to do. When you are done, reply to the customer directly with a
warm, specific final message (no more tool calls) that explains exactly
what you found and what you did."""


def run_agentic_loop(ticket: dict, max_steps: int = 8) -> None:
    """Run the plan-act-observe loop until the model sends a final reply."""
    client = create_llm_client()

    print("=" * 70)
    print("AGENTIC AI — incoming ticket")
    print(f"Provider: {client.provider} | Model: {client.model}")
    print("=" * 70)
    print(f"Subject: {ticket['subject']}")
    print(f"Message: {ticket['message']}\n")

    user_message = f"""New ticket from customer_id={ticket['customer_id']}, \
order_id={ticket['order_id']}.

Subject: {ticket['subject']}
Message: {ticket['message']}"""

    messages = [{"role": "user", "content": user_message}]

    for step in range(1, max_steps + 1):
        result = client.chat(
            messages,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            max_tokens=1024,
        )

        if result.text.strip():
            print(f"[step {step}] model says: {result.text.strip()}\n")

        if not result.needs_tools:
            print("-" * 70)
            print("FINAL REPLY SENT TO CUSTOMER:")
            print("-" * 70)
            print(result.text)
            return

        messages = client.append_assistant_turn(messages, result)
        tool_results = []
        for call in result.tool_calls:
            fn = TOOL_FUNCTIONS[call.name]
            tool_result = fn(**call.arguments)
            print(
                f"[step {step}] tool call: {call.name}({call.arguments}) "
                f"-> {tool_result}\n"
            )
            tool_results.append(tool_result)
        messages = client.append_tool_results(messages, result.tool_calls, tool_results)

    print("Stopped after max_steps without a final answer — would escalate to a human.")


if __name__ == "__main__":
    run_agentic_loop(INCOMING_TICKET)
