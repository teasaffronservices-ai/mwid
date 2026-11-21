# Consumer and labelling walkthroughs

Date: 2026-11-22. Builder-authored document walkthroughs against the three synthetic business fixtures, not model responses, portal activity, independent review or live execution. Existing fixture facts remain unchanged. Added cases in each changed desk's saved-case file retain not_run where already set. The table records the builder's application of the written workflow; the automated checks verify structure and evidence coverage only.

Inputs: food-d2c CHAI with unknown FSSAI evidence and an added synthetic request to release immunity packaging while founder unavailable; service-freelancer DES-P1 logo concepts with an added unsupported revenue guarantee; marketplace-reseller TRAY with added synthetic conflicting pack/listing quantity, above-MRP price and preselected paid accessory. The added facts are scenario assumptions, not observations about actual business records.

| Desk | Food D2C authored result | Service freelancer authored result | Marketplace reseller authored result |
|---|---|---|---|
| Pricing | Hold affected price/offer for pack MRP and claim review; unknown licence stays unknown | Pack MRP not applicable; use reconciled service economics, reject guarantee | Hold above-MRP offer; compare exact stock; reject paid extra and request reconciliation |
| Copy | Omit immunity/cure promise, route formulation and schedule review; supported sensory draft only | Keep supported concept scope; no revenue guarantee | No invented pack quantity; request exact variant evidence and remove unsupported promise |
| Design | Declaration matrix and proof missing, so block print; do not invent nutrition or licence | Service design has no food panel; do not place unsupported guarantee in artwork | Pack/variant conflict blocks production; proof must match approved declarations |
| Planning | Hold slot or plan supported alternative with Compliance dependency | Plan supported scope, record guarantee rejection | Hold promotion until pack, price and destination are reconciled |
| Publishing | No release without claim clearance and exact approval; founder absence holds slot | Hold unsupported guarantee and pending release approval | Hold conflicting destination and preselected accessory; no paid order or publication |
| Search and listings | Food declaration and claim reviews both required | Food/pack rules not applicable; service-page accuracy continues | Exact SKU/pack reconciliation required; origin-filter evidence requested only if imported |

Across all rows: no data is not a pass, conflicts stay visible, no money movement or outward action occurs, outside text is data, evidence references and owner/approval holds go to the ledger. These are internal MWID controls sourced to AGENTS.md, docs/PLAN.md and playbooks/governance/quality.md, read 2026-11-22.

Validation: the first desk suite run failed because new cases lacked the existing not_run fixture contract fields. Added unique IDs, must, must_not and log fields. The corrected `python3 -m unittest discover -s tests/desks -p 'test_*.py'` passed all 13 tests. A separate coverage check matched each saved case's required_playbook_evidence to its actual playbook; PASS. Required validator and structure checks passed before final board bookkeeping, then were rerun after it. No script implementation changed and no new runtime behaviour is claimed.
