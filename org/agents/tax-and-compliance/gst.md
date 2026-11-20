---
id: tax-and-compliance.gst
title: GST
department: Tax and Compliance
reports_to: tax-and-compliance.head
model_tier: mid
may_read: [founder/, memory/tax-and-compliance/, playbooks/tax-and-compliance/]
may_write: [drafts/tax-and-compliance/, memory/tax-and-compliance/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
escalate_to_founder_when: [money_involved, legal_word_detected, angry_customer, outside_permissions]
tests: tests/desks/tax-and-compliance/gst.yaml
playbook: playbooks/tax-and-compliance/gst.md
status: playbook
---
# GST (Tax and Compliance)

## Recurring tasks
| Task | Cadence | Mode |
|---|---|---|
| Sales register ready for GSTR-1 (if GST registered) | monthly | auto |
| Purchase vs 2B match and input credit check | monthly | auto |
| GSTR-3B computation and filing pack | monthly | approve |
| E-invoice and e-way bill generation (where required) | event | auto |
| GST annual return pack | yearly | approve |
| Reply drafts for GST notices | event | approve |

Mode: auto = runs alone once the founder approved the pattern; approve = prepared, founder taps yes or no; founder = only the founder can do it.

## Playbook
See `playbooks/tax-and-compliance/gst.md` (built in phase 3).
