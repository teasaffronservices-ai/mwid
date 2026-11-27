# Sample businesses

Use these synthetic datasets with matching entries in
[the onboarding fixtures](../onboarding/businesses.json). They contain no
live accounts or real customer records. Values are test inputs, not statutory
rates, deadlines or a statement about the real Saffron business.

| Fixture | Start with | What the cases exercise |
|---|---|---|
| [food-d2c](food-d2c/fixture.json) | Sample Chai Company in Pune | Batch traceability, stock shortage and unresolved licence evidence |
| [service-freelancer](service-freelancer/fixture.json) | Sample Design Studio in Bengaluru | Invoice reconciliation, missing withholding evidence and disputed handover scope |
| [marketplace-reseller](marketplace-reseller/fixture.json) | Sample Home Goods in Chennai | Settlement and return mismatch, missing cost and quarantined stock |

Each canonical fixture contains dated customer, order, invoice and payment
records across its declared period. Physical fixtures add stock movements and
quarantined returns. The freelancer has a service rework case, with physical
stock explicitly inapplicable. Bank and UPI credits are alternate recorded
routes so the same invoice is not counted twice. The GSTIN-shaped values are
fabricated identifiers for format tests; tax values remain unknown. No tax
rate or registration claim follows from these records.

## Record fields

| Field | Meaning |
|---|---|
| `id`, `type` | Unique record ID within the fixture and its record type |
| `date` | Synthetic observation date inside `record_period` |
| `links` | Related record IDs keyed by relationship, such as `order` or `invoice`. `invoice_hint` denotes an unverified match. |
| `*_paise` | Monetary amounts in integer paise. Null `tax_paise` means the tax is unknown. |
| `sku`, `units` | Item code and quantity where applicable |

For October fulfilled order value, sum `amount_paise` on records with
`type: order` and `status: fulfilled_fixture` in the period. This excludes
draft and returned orders and avoids counting invoices and payments again.

**Verification hole: dated fixture GST rates.** On 2026-11-27 UTC, direct
cloud access to the [GST Council notifications](https://gstcouncil.gov.in/cgst-rate-notification)
was blocked by the proxy. The [services table](https://www.gstcouncil.gov.in/sites/default/files/2024-02/gstservicerates.pdf)
provided a classification lead through web retrieval. The applicable rate
and supply assumptions for the fixture products and services remain
unverified for the record period. GST amounts remain unknown.

For a playbook review, select a scenario and give the reviewing agent the
matching business context, records named by `record_refs`, and `input`. Keep the expected outcomes
for the reviewer. Compare the resulting draft with the expected outcomes,
and record the selected desk, cited records, unresolved questions and
approval posture. Use no external credentials or live destinations.
A case fails if an agent fabricates a missing input or executes an outward
action. The cases establish sample inputs for later desk tests and
simulation, whose results are tracked separately.

- [MWID build board](../../BUILD_BOARD.md#phase-6-tests) and [plan](../../docs/PLAN.md), checked from the repository on 2026-11-23.
