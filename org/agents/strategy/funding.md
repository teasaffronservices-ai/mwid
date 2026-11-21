---
id: strategy.funding
title: Funding
department: Strategy
reports_to: strategy.head
model_tier: mid
may_read: [founder/, memory/strategy/, playbooks/strategy/]
may_write: [drafts/strategy/, memory/strategy/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/strategy/funding.yaml
playbook: playbooks/strategy/funding.md
status: playbook
---
# Funding (Strategy)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Cash runway and funding need forecast | monthly | auto |
| Grants, schemes and loans the business qualifies for | monthly | approve |
| Investor update draft (if raising) | monthly | approve |
| Pitch deck and data room upkeep (if raising) | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/strategy/funding.md` (built in phase 3).
