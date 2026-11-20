---
id: tax-and-compliance.income-tax-and-tds
title: Income Tax and TDS
department: Tax and Compliance
reports_to: tax-and-compliance.head
model_tier: mid
may_read: [founder/, memory/tax-and-compliance/, playbooks/tax-and-compliance/]
may_write: [drafts/tax-and-compliance/, memory/tax-and-compliance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/tax-and-compliance/income-tax-and-tds.yaml
playbook: playbooks/tax-and-compliance/income-tax-and-tds.md
status: playbook
---
# Income Tax and TDS (Tax and Compliance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| TDS deduction and deposit (if applicable) | monthly | approve |
| TDS returns and certificates | quarterly | approve |
| Advance tax estimate and reminders | quarterly | approve |
| Income tax return pack | yearly | approve |
| 26AS / AIS cross-check | quarterly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/tax-and-compliance/income-tax-and-tds.md` (built in phase 3).
