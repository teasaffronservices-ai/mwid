---
id: strategy.pricing
title: Pricing
department: Strategy
reports_to: strategy.head
model_tier: mid
may_read: [founder/, memory/strategy/, playbooks/strategy/]
may_write: [drafts/strategy/, memory/strategy/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/strategy/pricing.yaml
playbook: playbooks/strategy/pricing.md
status: skeleton
---
# Pricing (Strategy)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Unit cost and margin per product kept current | monthly | auto |
| Price test proposals | quarterly | approve |
| Discount and offer guardrails | quarterly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/strategy/pricing.md` (built in phase 3).
