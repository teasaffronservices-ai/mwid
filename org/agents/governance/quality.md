---
id: governance.quality
title: Quality
department: Governance
reports_to: governance.head
model_tier: cheap
may_read: [founder/, memory/governance/, playbooks/governance/]
may_write: [drafts/governance/, memory/governance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/governance/quality.yaml
playbook: playbooks/governance/quality.md
status: playbook
---
# Quality (Governance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Second-agent check before anything leaves the company | event | auto |
| Scenario tests on every playbook change | event | auto |
| Error log review and fix proposals | weekly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/governance/quality.md` (built in phase 3).
