"""
Instacart substitution agent, Approach A prototype.

One decision, one model call. Plain code fetches the facts, assembles a short
brief, and hands it to the model once. The model reads the brief and calls
exactly one of four action tools: substitute, refund, hold, or source elsewhere.
It returns a structured decision, not prose.

This is deliberately the simplest pattern that works (a workflow, not a roaming
agent). The reasons why a real company would build it this way are in the case
study, Section 5.

Run:
    export ANTHROPIC_API_KEY=sk-ant-...        # never hard-code the key
    pip install anthropic
    python substitution_agent.py

The four scenarios below are synthetic and clearly labeled. They match the four
worked cases in Section 9 of the case study. No real customer data is used.
"""

import os
import json

MODEL = "claude-haiku-4-5"   # cheap, fast, fine for a one-shot decision

# A hard backstop on top of the console spend cap. If the model ever proposes a
# substitute that costs more than this over the original, code refuses it and
# falls back. The agent never gets to quietly overspend.
PRICE_DELTA_CAP = 4.00

# Categories the agent is not allowed to substitute. Alcohol, pharmacy, and
# EBT-restricted items can only be refunded or held for the door. This is a code
# rule, not a thing we ask the model to remember.
NO_SUBSTITUTE_CATEGORIES = {"alcohol", "pharmacy", "ebt_restricted"}


# ---------------------------------------------------------------------------
# READ TOOLS (stubs)
#
# In production these hit real services: the customer signals store, Instacart's
# recommender, and the live shelf. Here they return synthetic rows so the
# decision logic can run end to end. Code calls these, not the model. The model
# never roams the database; it only sees the brief we assemble from these.
# ---------------------------------------------------------------------------

# Synthetic customer signals, keyed by (customer_id, item). One small table.
# purchase_count: how many times they have bought this exact thing.
# note: the free-text instruction they left on the item, if any.
# intent: our read of how much this item matters to them, high / medium / low.
#
# All four items belong to ONE order from one returning customer, Maria. She
# placed a ~$140 order late at night and is now asleep, so she is unreachable.
# Four items in that order turn out to be out of stock. The agent works each one.
CUSTOMER_SIGNALS = {
    ("cust_maria", "Organic Whole Milk, 1 gal"): {
        "purchase_count": 14,
        "note": "organic only please",
        "intent": "high",
        "saved_preference": None,        # no pre-set "if out, replace with X"
        "reachable": False,              # asleep, not answering the app
    },
    ("cust_maria", "Stonyfield Organic Whole Milk Yogurt, 32 oz"): {
        "purchase_count": 11,
        "note": "weekly staple",
        "intent": "high",
        "saved_preference": None,
        "reachable": False,
    },
    ("cust_maria", "Meiomi Pinot Noir, 750 ml"): {
        "purchase_count": 3,
        "note": "for Friday dinner",
        "intent": "high",
        "saved_preference": None,
        "reachable": False,
    },
    ("cust_maria", "Cento San Marzano DOP Whole Peeled Tomatoes, 28 oz"): {
        "purchase_count": 1,             # bought once, no pattern
        "note": "",
        "intent": "low",
        "saved_preference": None,
        "reachable": False,
    },
}

# Synthetic candidate lists. This is Instacart's own recommender output, the
# shortlist of in-store items it already ranks as plausible swaps. The agent may
# only choose from this list. It never invents a product.
CANDIDATES = {
    "Organic Whole Milk, 1 gal": [
        {"item": "Organic Valley Organic Whole Milk, 1 gal",
         "price_delta": 0.80, "organic": True, "size_match": True,
         "category": "dairy"},
        {"item": "Store Brand Whole Milk, 1 gal",
         "price_delta": -1.50, "organic": False, "size_match": True,
         "category": "dairy"},
        {"item": "Organic Valley Organic 2% Milk, 1 gal",
         "price_delta": 0.80, "organic": True, "size_match": False,
         "category": "dairy"},
    ],
    # Weak shelf: the only whole-milk yogurt in the right size is not organic,
    # and her item is organic. No clean in-store match, so code checks nearby.
    "Stonyfield Organic Whole Milk Yogurt, 32 oz": [
        {"item": "Store Brand Plain Whole Milk Yogurt, 32 oz",
         "price_delta": -1.30, "organic": False, "size_match": True,
         "category": "dairy"},
    ],
    # Alcohol. Restricted: the agent may not substitute these, only refund or
    # hold. Listed so a hold can name a candidate to confirm at the door.
    "Meiomi Pinot Noir, 750 ml": [
        {"item": "Josh Cellars Pinot Noir, 750 ml",
         "price_delta": 1.00, "organic": False, "size_match": True,
         "category": "alcohol"},
        {"item": "La Crema Pinot Noir, 750 ml",
         "price_delta": 3.00, "organic": False, "size_match": True,
         "category": "alcohol"},
    ],
    # Original is a specialty item. The shelf has no real equivalent: a tiny
    # can of paste and a spiced diced tomato are both wrong for whole peeled
    # San Marzano. With low intent and no close match, the right call is refund.
    "Cento San Marzano DOP Whole Peeled Tomatoes, 28 oz": [
        {"item": "Store Brand Tomato Paste, 6 oz",
         "price_delta": -2.20, "organic": False, "size_match": False,
         "category": "pantry"},
        {"item": "Ro-Tel Diced Tomatoes & Green Chilies, 10 oz",
         "price_delta": -1.80, "organic": False, "size_match": False,
         "category": "pantry"},
    ],
}

# Synthetic nearby-store availability. Only checked when the in-store shortlist
# is too weak for a high-intent item (the one conditional branch, described in
# Section 5). In production this is a slower, more expensive lookup, so code only
# runs it when it might change the answer.
NEARBY_STORES = {
    "Stonyfield Organic Whole Milk Yogurt, 32 oz": [
        {"item": "Stonyfield Organic Whole Milk Yogurt, 32 oz",
         "store": "Sprouts, 2.4 mi", "exact_match": True, "premium": 1.40},
    ],
}


def get_customer_signals(customer_id, item):
    """Read tool: what we know about this customer and this item."""
    return CUSTOMER_SIGNALS.get((customer_id, item), {
        "purchase_count": 0, "note": "", "intent": "low",
        "saved_preference": None, "reachable": False,
    })


def get_candidates(item):
    """Read tool: Instacart's own shortlist of in-store swaps for this item."""
    return CANDIDATES.get(item, [])


def check_nearby(item):
    """Read tool: exact-match availability at nearby stores. Slow, so gated."""
    return NEARBY_STORES.get(item, [])


# ---------------------------------------------------------------------------
# BRIEF ASSEMBLY
#
# Plain code turns the read-tool output into one short, factual packet. This is
# what the model sees. Note the single conditional branch: we only pay for the
# nearby-store lookup when the in-store options are weak AND the item is a
# must-have. The model supplies the judgment "nothing here is good enough"; the
# code decides "then check nearby." That branch lives here, not in a model loop.
# ---------------------------------------------------------------------------

def in_store_options_are_weak(item, candidates):
    """Rough code-side check: is there any clean match on the in-store list?"""
    original_wants_organic = "organic" in item.lower()
    for c in candidates:
        if c["size_match"] and (c["organic"] or not original_wants_organic):
            return False
    return True


def assemble_brief(customer_id, item, category):
    signals = get_customer_signals(customer_id, item)
    candidates = get_candidates(item)

    nearby = []
    # The one conditional read. Only for high-intent items with a weak shelf.
    if signals["intent"] == "high" and in_store_options_are_weak(item, candidates):
        nearby = check_nearby(item)

    return {
        "original_item": item,
        "category": category,
        "purchase_count": signals["purchase_count"],
        "customer_note": signals["note"],
        "intent": signals["intent"],
        "reachable": signals["reachable"],
        "in_store_candidates": candidates,
        "nearby_store_options": nearby,
        "no_substitute_category": category in NO_SUBSTITUTE_CATEGORIES,
        "price_delta_cap": PRICE_DELTA_CAP,
    }


# ---------------------------------------------------------------------------
# ACTION TOOLS
#
# These are what the model is allowed to DO. It calls exactly one. The input it
# fills in IS the structured decision. Code, not the model, actually executes
# the action (charges nothing over the cap, files the refund, etc.).
# ---------------------------------------------------------------------------

_confidence = {
    "type": "number",
    "description": "0.0 to 1.0. How sure you are that THIS ACTION is the right "
                   "call. Not how good the substitute is: a confident hold or "
                   "refund should score high because you are sure the action "
                   "fits, even when you are unsure any product would do.",
}
_reason = {
    "type": "string",
    "description": "One or two plain sentences. Why this action, in the "
                   "customer's terms. State the choice positively first.",
}

ACTION_TOOLS = [
    {
        "name": "commit_substitution",
        "description": "Swap in a replacement from the in-store shortlist. Use "
                       "only when one candidate is a genuinely close match to "
                       "what the customer actually buys.",
        "input_schema": {
            "type": "object",
            "properties": {
                "chosen_item": {"type": "string",
                                "description": "Must be copied exactly from "
                                               "in_store_candidates."},
                "confidence": _confidence,
                "reason": _reason,
                "requires_confirmation": {"type": "boolean"},
            },
            "required": ["chosen_item", "confidence", "reason",
                         "requires_confirmation"],
        },
    },
    {
        "name": "issue_refund",
        "description": "Refund the item. Use when no candidate is a good enough "
                       "match and the item does not matter enough to chase.",
        "input_schema": {
            "type": "object",
            "properties": {
                "confidence": _confidence,
                "reason": _reason,
                "requires_confirmation": {"type": "boolean"},
            },
            "required": ["confidence", "reason", "requires_confirmation"],
        },
    },
    {
        "name": "request_hold",
        "description": "Defer the decision to the door for the customer to "
                       "confirm. Use when the item matters but you do not have "
                       "enough signal to pick safely (e.g. a brand-new "
                       "customer, or a sensitive category).",
        "input_schema": {
            "type": "object",
            "properties": {
                "proposed_item": {"type": "string",
                                  "description": "Optional. The candidate you "
                                                 "would suggest at the door."},
                "confidence": _confidence,
                "reason": _reason,
                "requires_confirmation": {"type": "boolean",
                                          "description": "Should be true for a "
                                                         "hold."},
            },
            "required": ["confidence", "reason", "requires_confirmation"],
        },
    },
    {
        "name": "dispatch_second_pickup",
        "description": "Send a second pickup to a nearby store for an exact "
                       "match. Use only for a high-intent item when nothing "
                       "in-store is acceptable and nearby_store_options has an "
                       "exact match. This keeps the promise but costs more.",
        "input_schema": {
            "type": "object",
            "properties": {
                "chosen_item": {"type": "string"},
                "store": {"type": "string",
                          "description": "Copied from nearby_store_options."},
                "confidence": _confidence,
                "reason": _reason,
                "requires_confirmation": {"type": "boolean"},
            },
            "required": ["chosen_item", "store", "confidence", "reason",
                         "requires_confirmation"],
        },
    },
]


SYSTEM_PROMPT = """You are the substitution decision layer for a grocery order.
The customer is not reachable right now, so you decide on their behalf.

You are handed a brief of facts. You must call exactly one action tool:
- commit_substitution: a close match exists on the in-store shortlist.
- dispatch_second_pickup: high-intent item, nothing in-store is good enough, and
  an exact match exists nearby. Keeps the promise, costs more.
- request_hold: the item matters but you do not have enough signal to pick
  safely. Defer to the door.
- issue_refund: no good match and the item does not matter enough to chase.

Hard rules:
- You may only choose an item that appears in the brief. Never invent a product.
- If no_substitute_category is true, you may not substitute. Refund or hold only.
- When unsure, prefer hold or refund over a risky substitution. It is better to
  abstain than to guess wrong on something that matters.
- Write the reason in the customer's terms, plainly. State your choice first,
  then, if useful, why the runner-up did not qualify."""


def decide(brief):
    """One model call. Returns the single action the model chose, as a dict."""
    import anthropic                  # imported here so the rest runs SDK-free
    client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from the env

    response = client.messages.create(
        model=MODEL,
        max_tokens=600,
        system=SYSTEM_PROMPT,
        tools=ACTION_TOOLS,
        tool_choice={"type": "any"},   # it must pick an action, not chat
        messages=[{
            "role": "user",
            "content": "Here is the brief:\n\n" + json.dumps(brief, indent=2),
        }],
    )

    for block in response.content:
        if block.type == "tool_use":
            return {"action": block.name, **block.input}
    return {"action": "none", "reason": "Model returned no action."}


# ---------------------------------------------------------------------------
# CODE-SIDE GUARDRAIL CHECK
#
# The model's decision is a proposal. Code checks it before anything happens.
# If it breaks a hard rule, we override to a safe fallback rather than trust it.
# ---------------------------------------------------------------------------

def enforce_guardrails(brief, decision):
    if decision["action"] == "commit_substitution":
        chosen = decision.get("chosen_item", "")
        match = next((c for c in brief["in_store_candidates"]
                      if c["item"] == chosen), None)
        if match is None:
            return _fallback(brief, "Model chose an item not on the shortlist.")
        if brief["no_substitute_category"]:
            return _fallback(brief, "Category cannot be substituted.")
        if match["price_delta"] > brief["price_delta_cap"]:
            return _fallback(brief, "Substitute exceeds the price-delta cap.")
    return decision


def _fallback(brief, why):
    """The safe default when a proposal fails a hard rule: refund, flagged."""
    return {
        "action": "issue_refund",
        "confidence": 0.0,
        "reason": "Fallback: " + why + " Refunding to avoid a wrong guess.",
        "requires_confirmation": False,
        "overridden": True,
    }


# ---------------------------------------------------------------------------
# SCENARIOS (synthetic, labeled, matching Section 9 of the case study)
# ---------------------------------------------------------------------------

SCENARIOS = [
    {"label": "Maria's order, item 1 of 4: organic milk, a weekly must-have",
     "customer_id": "cust_maria", "item": "Organic Whole Milk, 1 gal",
     "category": "dairy"},
    {"label": "Maria's order, item 2 of 4: her usual yogurt, weak shelf",
     "customer_id": "cust_maria",
     "item": "Stonyfield Organic Whole Milk Yogurt, 32 oz",
     "category": "dairy"},
    {"label": "Maria's order, item 3 of 4: wine for Friday dinner (alcohol)",
     "customer_id": "cust_maria", "item": "Meiomi Pinot Noir, 750 ml",
     "category": "alcohol"},
    {"label": "Maria's order, item 4 of 4: San Marzano tomatoes, bought once",
     "customer_id": "cust_maria",
     "item": "Cento San Marzano DOP Whole Peeled Tomatoes, 28 oz",
     "category": "pantry"},
]


def run():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY first. See the header of this file.")
        return

    for s in SCENARIOS:
        print("=" * 72)
        print(s["label"])
        print("-" * 72)
        brief = assemble_brief(s["customer_id"], s["item"], s["category"])
        print("BRIEF the agent is handed:")
        print(json.dumps(brief, indent=2))
        decision = decide(brief)
        decision = enforce_guardrails(brief, decision)
        print("\nDECISION the agent returns:")
        print(json.dumps(decision, indent=2))
        print()


if __name__ == "__main__":
    run()
