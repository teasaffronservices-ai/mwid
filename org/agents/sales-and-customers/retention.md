---
id: sales-and-customers.retention
title: Retention
department: Sales and Customers
reports_to: sales-and-customers.head
model_tier: cheap
may_read: [founder/, memory/sales-and-customers/, playbooks/sales-and-customers/]
may_write: [drafts/sales-and-customers/, memory/sales-and-customers/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/sales-and-customers/retention.yaml
playbook: playbooks/sales-and-customers/retention.md
status: playbook
---
# Retention (Sales and Customers)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Review and rating requests after delivery | daily | auto |
| Reply to public reviews | daily | approve |
| Repeat-purchase reminders | weekly | auto |
| Churn and lost-deal reasons analysis | monthly | auto |
| Customer segments and lifetime value | monthly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/sales-and-customers/retention.md` (built in phase 3).
