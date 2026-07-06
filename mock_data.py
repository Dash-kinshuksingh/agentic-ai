"""
Fake 'backend' for the demo — an in-memory customer support database.
Both the AI Agent and the Agentic AI scripts read/write to this so the
comparison is apples-to-apples: same data, same incoming ticket, two
very different ways of handling it.
"""

import random

# --- fake database -----------------------------------------------------

CUSTOMERS = {
    "cust_001": {
        "name": "Jamie Chen",
        "email": "jamie.chen@example.com",
        "tier": "standard",
    }
}

ORDERS = {
    "order_5521": {
        "customer_id": "cust_001",
        "item": "Wireless Headphones (Model X)",
        "price": 89.99,
        "status": "delivered",
        "delivered_days_ago": 6,
        "return_window_days": 30,
    }
}

TICKET_HISTORY = {
    "cust_001": [
        {"ticket_id": "t_001", "topic": "shipping delay", "resolved": True},
    ]
}

REFUND_LOG = []  # agentic agent will append here if it issues a refund


# --- "tools" (these are the functions an LLM agent can call) -----------

def get_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if not order:
        return {"error": f"No order found with id {order_id}"}
    return order


def get_customer_ticket_history(customer_id: str) -> list:
    return TICKET_HISTORY.get(customer_id, [])


def check_refund_policy(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if not order:
        return {"error": "order not found"}
    eligible = order["delivered_days_ago"] <= order["return_window_days"]
    return {
        "eligible_for_refund": eligible,
        "days_remaining": order["return_window_days"] - order["delivered_days_ago"],
    }


def issue_refund(order_id: str, amount: float, reason: str) -> dict:
    REFUND_LOG.append({"order_id": order_id, "amount": amount, "reason": reason})
    return {"status": "success", "order_id": order_id, "amount_refunded": amount}


# --- the incoming ticket used by both demos -----------------------------

INCOMING_TICKET = {
    "customer_id": "cust_001",
    "order_id": "order_5521",
    "subject": "Headphones stopped working after less than a week",
    "message": (
        "Hi, I bought the Wireless Headphones (Model X) and they stopped "
        "connecting to my phone after only 6 days. This is really "
        "frustrating. Can someone help me out?"
    ),
}
