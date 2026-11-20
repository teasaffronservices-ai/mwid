---
id: finance.banking-and-credit
title: Banking and Credit
department: Finance
reports_to: finance.head
model_tier: cheap
may_read: [founder/, memory/finance/, playbooks/finance/]
may_write: [drafts/finance/, memory/finance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/finance/banking-and-credit.yaml
playbook: playbooks/finance/banking-and-credit.md
status: playbook
---
# Banking and Credit (Finance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Loan and credit card dues | monthly | auto |
| Credit score and limits watch | quarterly | auto |
| Insurance cover review | yearly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/finance/banking-and-credit.md` (built in phase 3).
