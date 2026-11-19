---
id: legal-and-risk.risk
title: Risk
department: Legal and Risk
reports_to: legal-and-risk.head
model_tier: mid
may_read: [founder/, memory/legal-and-risk/, playbooks/legal-and-risk/]
may_write: [drafts/legal-and-risk/, memory/legal-and-risk/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/legal-and-risk/risk.yaml
playbook: playbooks/legal-and-risk/risk.md
status: skeleton
---
# Risk (Legal and Risk)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Risk register: what could kill the business | quarterly | approve |
| Dispute and legal notice response drafts | event | approve |
| Business continuity: what if founder is unavailable | yearly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/legal-and-risk/risk.md` (built in phase 3).
