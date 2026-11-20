---
id: people.team-running
title: Team Running
department: People
reports_to: people.head
model_tier: mid
may_read: [founder/, memory/people/, playbooks/people/]
may_write: [drafts/people/, memory/people/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/people/team-running.yaml
playbook: playbooks/people/team-running.md
status: playbook
---
# Team Running (People)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Payroll computation | monthly | approve |
| PF / ESI / labour compliance (if applicable) | monthly | approve |
| Attendance and leave | daily | auto |
| Performance check-ins | monthly | approve |
| Exit, full-and-final and access removal | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/people/team-running.md` (built in phase 3).
