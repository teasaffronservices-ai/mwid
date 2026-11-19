---
id: founder-office.calendar-and-inbox
title: Calendar and Inbox
department: Founder Office
reports_to: founder-office.head
model_tier: cheap
may_read: [founder/, memory/founder-office/, playbooks/founder-office/]
may_write: [drafts/founder-office/, memory/founder-office/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/founder-office/calendar-and-inbox.yaml
playbook: playbooks/founder-office/calendar-and-inbox.md
status: skeleton
---
# Calendar and Inbox (Founder Office)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Triage email and messages into act / reply / ignore | hourly | auto |
| Draft replies in founder's voice | event | approve |
| Schedule meetings and send reminders | event | auto |
| Prepare a one-page brief before every meeting | event | auto |
| Log promises made in meetings and chase them | event | auto |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/founder-office/calendar-and-inbox.md` (built in phase 3).
