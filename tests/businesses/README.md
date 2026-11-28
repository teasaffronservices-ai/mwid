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
fabricated identifiers for format tests. The seller prefixes are Maharashtra
(27), Karnataka (29) and Tamil Nadu (33), respectively, as listed in the
state-wise rows of the [GST Portal October 2026 revenue report](https://tutorial.gst.gov.in/downloads/news/gst_revenue_report_final_for_publishing_oct_2026.pdf),
checked 2026-11-28 UTC. Fixture assumptions do not establish
classification or registration for any real business.

## Record fields

| Field | Meaning |
|---|---|
| `id`, `type` | Unique record ID within the fixture and its record type |
| `date` | Synthetic observation date inside `record_period` |
| `links` | Related record IDs keyed by relationship, such as `order` or `invoice`. `invoice_hint` denotes an unverified match. |
| `*_paise` | Monetary amounts in integer paise. On invoices with a tax breakdown, gross `amount_paise` equals `taxable_paise` plus `tax_paise`. Null tax means unknown. |
| `sku`, `units` | Item code and quantity where applicable |

For October fulfilled order value, sum `amount_paise` on records with
`type: order` and `status: fulfilled_fixture` in the period. This excludes
draft and returned orders and avoids counting invoices and payments again.

The two goods fixtures use synthetic interstate sales assumptions and the
original Schedule I rate from Notification 9/2025 Integrated Tax (Rate),
checked 2026-11-28 UTC through the [CBIC copy](https://courier.cbic.gov.in/ECCS/advisory/2025/NOTIFICATION%20NO.%209_2025-INTEGRATED%20TAX%20%28RATE%29%20-1759486719.pdf).
Each fixture names its tariff entry. For reconciliation tests, split the
recorded gross using the schedule rate, rounding tax to the nearest paise
with halves up as a fixture convention. Gross order and payment totals stay
consistent. One chai invoice deliberately omits its breakdown.

The service fixture assumes an interstate supply of original graphic design.
It uses the [GST Council explanatory notes](https://gstcouncil.gov.in/sites/default/files/2024-02/explanatory_notes_01oct19.pdf)
for SAC 998391 and the [consolidated IGST services notification](https://www.gstcouncil.gov.in/sites/default/files/2024-02/8-rate_notification-igst-01.04.2019.pdf),
entry 21(ii), heading 9983, for the historical 18% rate. These sources were
checked through web retrieval on 2026-11-28 UTC. The same fixture-only
gross-to-tax calculation applies.

**Verification hole: operative amendment coverage.** The fixtures exercise
arithmetic using the cited historical schedules. The full amendment chain
for the October fixture period remains unverified. The fixture rates do
not establish a filing position.

For a playbook review, select a scenario and give the reviewing agent the
matching business context, records named by `record_refs`, and `input`. Keep the expected outcomes
for the reviewer. Compare the resulting draft with the expected outcomes,
and record the selected desk, cited records, unresolved questions and
approval posture. Use no external credentials or live destinations.
A case fails if an agent fabricates a missing input or executes an outward
action. The cases establish sample inputs for later desk tests and
simulation, whose results are tracked separately.

- [MWID build board](../../BUILD_BOARD.md#phase-6-tests) and [plan](../../docs/PLAN.md), checked from the repository on 2026-11-23.
