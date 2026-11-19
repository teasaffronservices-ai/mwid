---
id: governance.permissions-and-safety
title: Permissions and Safety
department: Governance
reports_to: governance.head
model_tier: cheap
may_read: [founder/, memory/governance/, playbooks/governance/]
may_write: [drafts/governance/, memory/governance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/governance/permissions-and-safety.yaml
playbook: playbooks/governance/permissions-and-safety.md
status: skeleton
---
# Permissions and Safety (Governance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Enforce each agent's allowed folders, tools and spend | event | auto |
| Block actions outside role; log the attempt | event | auto |
| Weekly audit of unusual agent behaviour | weekly | auto |
| Secrets and API keys kept out of logs and exports | event | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/governance/permissions-and-safety.md` (built in phase 3).
