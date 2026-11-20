---
id: sales-and-customers.pipeline
title: Pipeline
department: Sales and Customers
reports_to: sales-and-customers.head
model_tier: mid
may_read: [founder/, memory/sales-and-customers/, playbooks/sales-and-customers/]
may_write: [drafts/sales-and-customers/, memory/sales-and-customers/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/sales-and-customers/pipeline.yaml
playbook: playbooks/sales-and-customers/pipeline.md
status: playbook
---
# Pipeline (Sales and Customers)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Capture every lead from every channel into one list | hourly | auto |
| Lead scoring and next action | daily | auto |
| Follow-up sequences | daily | auto |
| Quotes and proposals | event | approve |
| B2B prospect list building | weekly | approve |
| Negotiation prep: walk-away price and trade-offs | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/sales-and-customers/pipeline.md` (built in phase 3).
