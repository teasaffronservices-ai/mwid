---
id: tax-and-compliance.calendar
title: Calendar
department: Tax and Compliance
reports_to: tax-and-compliance.head
model_tier: mid
may_read: [founder/, memory/tax-and-compliance/, playbooks/tax-and-compliance/]
may_write: [drafts/tax-and-compliance/, memory/tax-and-compliance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/tax-and-compliance/calendar.yaml
playbook: playbooks/tax-and-compliance/calendar.md
status: skeleton
---
# Calendar (Tax and Compliance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Personalised compliance calendar from business type and state | setup | approve |
| Due-date alerts 7 days and 1 day ahead | daily | auto |
| Hand-off pack for CA when a filing needs a professional | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/tax-and-compliance/calendar.md` (built in phase 3).
