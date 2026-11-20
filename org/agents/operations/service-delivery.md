---
id: operations.service-delivery
title: Service Delivery
department: Operations
reports_to: operations.head
model_tier: mid
may_read: [founder/, memory/operations/, playbooks/operations/]
may_write: [drafts/operations/, memory/operations/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/operations/service-delivery.yaml
playbook: playbooks/operations/service-delivery.md
status: playbook
---
# Service Delivery (Operations)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Client project plans and milestones (service businesses) | event | approve |
| Bookings and appointment slots | hourly | auto |
| Asset or space rental schedule | daily | auto |
| Client handover and sign-off | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/operations/service-delivery.md` (built in phase 3).
