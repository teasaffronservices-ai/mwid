---
id: strategy.direction
title: Direction
department: Strategy
reports_to: strategy.head
model_tier: mid
may_read: [founder/, memory/strategy/, playbooks/strategy/]
may_write: [drafts/strategy/, memory/strategy/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/strategy/direction.yaml
playbook: playbooks/strategy/direction.md
status: playbook
---
# Direction (Strategy)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Set and review the yearly goal and quarterly targets | quarterly | founder |
| Business model check: who pays, why, margin per unit | quarterly | approve |
| Kill-or-double-down review of every product and channel | quarterly | approve |
| Scenario plan: best, base, worst for next 6 months | half-yearly | approve |
| Evaluate a new venture or idea the founder brings | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/strategy/direction.md` (built in phase 3).
