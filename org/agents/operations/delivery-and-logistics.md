---
id: operations.delivery-and-logistics
title: Delivery and Logistics
department: Operations
reports_to: operations.head
model_tier: cheap
may_read: [founder/, memory/operations/, playbooks/operations/]
may_write: [drafts/operations/, memory/operations/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/operations/delivery-and-logistics.yaml
playbook: playbooks/operations/delivery-and-logistics.md
status: playbook
---
# Delivery and Logistics (Operations)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Book couriers and print labels | daily | auto |
| Track shipments and flag delays | hourly | auto |
| Returns and courier claims | event | approve |
| Courier rate comparison | monthly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/operations/delivery-and-logistics.md` (built in phase 3).
