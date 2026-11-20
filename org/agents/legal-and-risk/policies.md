---
id: legal-and-risk.policies
title: Policies
department: Legal and Risk
reports_to: legal-and-risk.head
model_tier: cheap
may_read: [founder/, memory/legal-and-risk/, playbooks/legal-and-risk/]
may_write: [drafts/legal-and-risk/, memory/legal-and-risk/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/legal-and-risk/policies.yaml
playbook: playbooks/legal-and-risk/policies.md
status: playbook
---
# Policies (Legal and Risk)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Website terms, privacy policy, refund policy | setup | approve |
| Consumer law and advertising claim check on marketing | event | auto |
| Data protection consent and records (DPDP Act) | monthly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/legal-and-risk/policies.md` (built in phase 3).
