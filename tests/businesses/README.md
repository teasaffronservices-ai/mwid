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

For a playbook review, select a scenario and give the reviewing agent the
matching business context, records named by `record_refs`, and `input`. Keep the expected outcomes
for the reviewer. Compare the resulting draft with the expected outcomes,
and record the selected desk, cited records, unresolved questions and
approval posture. Use no external credentials or live destinations.
A case fails if an agent fabricates a missing input or executes an outward
action. The cases establish sample inputs for later desk tests and
simulation, whose results are tracked separately.

- [MWID build board](../../BUILD_BOARD.md#phase-6-tests) and [plan](../../docs/PLAN.md), checked from the repository on 2026-11-23.
