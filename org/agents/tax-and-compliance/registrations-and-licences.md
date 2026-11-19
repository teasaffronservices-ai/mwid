---
id: tax-and-compliance.registrations-and-licences
title: Registrations and Licences
department: Tax and Compliance
reports_to: tax-and-compliance.head
model_tier: mid
may_read: [founder/, memory/tax-and-compliance/, playbooks/tax-and-compliance/]
may_write: [drafts/tax-and-compliance/, memory/tax-and-compliance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/tax-and-compliance/registrations-and-licences.yaml
playbook: playbooks/tax-and-compliance/registrations-and-licences.md
status: skeleton
---
# Registrations and Licences (Tax and Compliance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Registration register: GST, Udyam, FSSAI, Shops Act, trade licence, IEC | setup | approve |
| Renewal reminders before expiry | monthly | auto |
| Company or LLP annual filings (if incorporated) | yearly | approve |
| Professional tax (where state applies) | monthly | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/tax-and-compliance/registrations-and-licences.md` (built in phase 3).
