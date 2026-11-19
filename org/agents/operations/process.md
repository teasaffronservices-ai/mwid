---
id: operations.process
title: Process
department: Operations
reports_to: operations.head
model_tier: cheap
may_read: [founder/, memory/operations/, playbooks/operations/]
may_write: [drafts/operations/, memory/operations/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/operations/process.yaml
playbook: playbooks/operations/process.md
status: skeleton
---
# Process (Operations)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Write and update standard operating procedures | monthly | auto |
| Bottleneck and time-waste review | monthly | approve |
| Office, utilities and subscriptions upkeep | monthly | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/operations/process.md` (built in phase 3).
