---
id: finance.reporting
title: Reporting
department: Finance
reports_to: finance.head
model_tier: cheap
may_read: [founder/, memory/finance/, playbooks/finance/]
may_write: [drafts/finance/, memory/finance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/finance/reporting.yaml
playbook: playbooks/finance/reporting.md
status: playbook
---
# Reporting (Finance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Profit and loss, balance sheet | monthly | auto |
| Budget vs actual and variance reasons | monthly | auto |
| Product and channel profitability | monthly | auto |
| Year-end closing pack for the accountant | yearly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/finance/reporting.md` (built in phase 3).
