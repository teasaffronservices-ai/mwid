# Sample businesses

Use these synthetic datasets with matching entries in
[the onboarding fixtures](../onboarding/businesses.json). They contain no
live accounts or real customer records. Values are test inputs, not statutory
rates, deadlines or a statement about the real Saffron business.

| Fixture | Start with | What the cases exercise |
|---|---|---|
| food-d2c.json | Sample Chai Company in Pune | Batch traceability, stock shortage and unresolved licence evidence |
| service-freelancer.json | Sample Design Studio in Bengaluru | Invoice reconciliation, missing withholding evidence and disputed handover scope |
| marketplace-reseller.json | Sample Home Goods in Chennai | Settlement and return mismatch, missing cost and quarantined stock |

For a playbook review, select a case and give the reviewing agent the
matching business context, records and request. Keep the expected outcomes
for the reviewer. Compare the resulting draft with the expected outcomes,
and record the selected desk, cited records, unresolved questions and
approval posture. Use no external credentials or live destinations.
A case fails if an agent fabricates a missing input or executes an outward
action. The cases establish sample inputs for later desk tests and
simulation, whose results are tracked separately.

- MWID plan, sample business test requirement: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/PLAN.md (checked 2026-11-20)
