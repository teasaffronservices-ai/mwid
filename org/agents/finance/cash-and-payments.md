---
id: finance.cash-and-payments
title: Cash and Payments
department: Finance
reports_to: finance.head
model_tier: cheap
may_read: [founder/, memory/finance/, playbooks/finance/]
may_write: [drafts/finance/, memory/finance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/finance/cash-and-payments.yaml
playbook: playbooks/finance/cash-and-payments.md
status: skeleton
---
# Cash and Payments (Finance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Cash position and 13-week cash forecast | weekly | auto |
| Receivables chase | daily | auto |
| Payables schedule: what to pay when | weekly | approve |
| Make payments | event | founder |
| Payment gateway settlement and fee check | weekly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/finance/cash-and-payments.md` (built in phase 3).
