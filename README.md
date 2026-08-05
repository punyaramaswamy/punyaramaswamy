# Instacart Substitution Agent

A design case study for an AI agent that decides what to do when a grocery item is out of stock and the customer cannot be reached. Instead of a blind refund or a random swap, the agent reads what it knows about the order and picks one of four actions: substitute a close match, source the exact item from a nearby store, hold for the customer to confirm, or refund.

## Live demo

Watch one order play out step by step, from a customer placing it and falling asleep to the agent working each out-of-stock item:

https://punyaramaswamy.github.io/punyaramaswamy/

## What is in here

- `index.html` is the interactive demo. It is a single self-contained page, no backend and no API key.
- `case-study.md` is the full write-up: the problem, the design, the guardrails, and the reasoning behind each decision.
- `prototype/substitution_agent.py` is the runnable prototype. Code assembles a brief of facts, hands it to the model once, and the model returns a single action through a tool call. Guardrails run in code before any decision is trusted.
- `prototype/sample_run.txt` is the recorded output of a real run.

## A note on honesty

The demo replays the actual model output recorded from a real run (claude-haiku-4-5). It does not call the model live. The inputs are synthetic and illustrative, not real customer data. Any success rates mentioned in the case study come from cited studies, not from these examples.
