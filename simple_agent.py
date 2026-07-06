"""
DEMO 1 of 2 — "AI Agent" (simple, non-agentic)

Pattern:  ticket -> one LLM call (classify) -> pick a canned template -> send

- Exactly one call to the model.
- No tools, no ability to look anything up.
- No memory of intermediate results, no retrying.
- Fast, cheap, fully predictable — but blind to the specifics of this order.

Run:
    copy .env.example to .env and set your API key
    python simple_agent.py
"""

from mock_data import INCOMING_TICKET
from llm import LLMClient, create_llm_client

# Fixed set of canned responses the "agent" is allowed to choose between.
# This is the entire extent of its knowledge — it cannot go look anything up.
TEMPLATES = {
    "shipping": (
        "Thanks for reaching out! It looks like your inquiry is related to "
        "shipping. Please allow 3-5 extra business days, or contact us again "
        "if your package hasn't arrived by then."
    ),
    "defective_product": (
        "We're sorry to hear your product isn't working as expected! Please "
        "visit our returns portal to start a standard return or exchange."
    ),
    "billing": (
        "Thanks for contacting us about a billing question. Our billing team "
        "will review your account and follow up within 2 business days."
    ),
    "other": (
        "Thanks for reaching out! A member of our support team will review "
        "your message and get back to you shortly."
    ),
}


def classify_ticket(client: LLMClient, ticket: dict) -> str:
    """The ONE and ONLY model call this agent ever makes."""
    prompt = f"""Classify the following customer support ticket into exactly
one of these categories: shipping, defective_product, billing, other.

Subject: {ticket['subject']}
Message: {ticket['message']}

Respond with only the category name, nothing else."""

    category = client.complete_text(prompt, max_tokens=20).lower()
    if category not in TEMPLATES:
        category = "other"
    return category


def handle_ticket(ticket: dict) -> None:
    client = create_llm_client()

    print("=" * 70)
    print("AI AGENT (simple) — incoming ticket")
    print(f"Provider: {client.provider} | Model: {client.model}")
    print("=" * 70)
    print(f"Subject: {ticket['subject']}")
    print(f"Message: {ticket['message']}\n")

    category = classify_ticket(client, ticket)
    print(f"[1 model call] classified as: '{category}'\n")

    reply = TEMPLATES[category]

    print("-" * 70)
    print("REPLY SENT (canned template, no order-specific detail):")
    print("-" * 70)
    print(reply)
    print()
    print("Note: this agent never looked up the order, never checked the")
    print("refund policy, and cannot take any action beyond sending text.")


if __name__ == "__main__":
    handle_ticket(INCOMING_TICKET)
