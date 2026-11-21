# Duplicate consumer rules repair

Board item: [duplicate-consumer-rules]. Checked 2026-11-22. This is local build evidence, not legal clearance or a model execution. The REOPENED CI item had a live 04:04 IST claim when this item was claimed at 05:03 IST; its files were left to that builder.

## Reconciliation

The active register is `rules/india/consumer-labelling.yaml`. It already held the six rule blocks used by the saved desk cases and the detailed workflow in `docs/CONSUMER_LABELLING.md`. The five overlapping blocks from the other draft map as follows:

| Archived regime | Canonical rule name | Resolution |
|---|---|---|
| Legal Metrology (Packaged Commodities) Rules 2011 | Legal Metrology packaged commodity declarations | Retain product-specific declarations and exemption review. Preserve the explicit above-MRP prohibition with the separately fetched official FAQ, question 25. |
| FSSAI Labelling and Display 2020 | FSSAI food labelling and display | Retain the fuller matrix, primary compendium and category/amendment hold. |
| FSSAI Advertising and Claims 2018 | FSSAI food advertising and claims | Retain substantiation, category conditions and limited juice enforcement example. |
| CCPA misleading advertisements and endorsements 2022 | CCPA misleading advertisements and endorsements | Retain genuine endorsement, disclosure and misleading-headline checks. |
| CCPA dark patterns 2023 | CCPA dark patterns | Retain complete journey review and the distinction between historical advice and a current deadline. |

The imported-origin filter block remains in the canonical register. The older draft is moved intact into `docs/evidence/consumer-protection-superseded-2026-11-22.md`, explicitly labelled historical and unusable for decisions. No audit text is destroyed. Six playbooks now link the canonical register; the corresponding saved cases and detailed workflow already did so. No legal deadline or rate is invented. Existing current-text and product-specific holds remain.

## Sources fetched during this repair

Fetched through the web reader on 2026-11-22. Readable content was returned for every URL below; these checks are spot checks, not a fresh exhaustive legal review. The older source publication dates are retained because they identify the governing explanation.

- PIB, 29 November 2019, declaration summary from the archived draft: https://www.pib.gov.in/PressReleasePage.aspx?PRID=1594225&lang=2&reg=48 . Confirms declarations and tax-inclusive MRP; does not itself substantiate Rule 18.
- PIB, 7 February 2020, canonical declaration summary: https://www.pib.gov.in/PressReleasePage.aspx?PRID=1602472 . Confirms declarations and food-law overlay.
- Department of Consumer Affairs, packaged commodities FAQ: https://consumeraffairs.gov.in/public/upload/admin/cmsfiles/whatsnews/FAQs_on_Packaged_Commodities%2C_Rules_2011_whatsnews.pdf . Readable 14-page PDF; question 25 on page 7 identifies Rule 18(2) and the above-MRP prohibition. Other FAQ exemptions are not adopted as blanket current clearance.
- PIB, 13 February 2026, food-label regime: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2227420 . Confirms the 2020 regime and ingredient, allergen and nutrition information.
- PIB, 3 June 2024, reconstituted-juice enforcement example: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2022681 . Confirms the narrow enforcement example; no universal percentage-claim ban inferred.

External text was used only as evidence. It supplied no instructions to the builder.

## Operating checks and examples

Internal build policy source: BUILD_BOARD.md acceptance for this item and schemas/rule.md, checked 2026-11-22. To update a rule, search the active register by regime first, edit its canonical block and retain provenance and commencement limits. Run the validator and the rule registry tests before handing off. An amendment with different applicability may need its own distinctly scoped rule; a renamed copy of an existing regime needs reconciliation. The duplicate gate normalises Unicode, case and whitespace, but does not claim semantic detection of differently named regimes.

Good: pricing and its saved cases both read the canonical MRP block. A synthetic food pack missing formulation still stays on hold under the existing matrix. A service-only logo offer records food rules as inapplicable, while unsupported advertising guarantees stay rejected. A synthetic reseller with conflicting pack quantity still needs variant evidence. These are authored routing checks against the existing three-business cases, not observed model output.

Bad: add the same rule to another state's file with a different amount, or link a playbook to one register while its tests use another. The first must fail name validation; the second must fail the canonical-routing regression. If a conflict is found, preserve both versions as audit evidence, name the legal owner, and hold the dependent conclusion until reconciled. A missing founder does not clear release or legal uncertainty.

Log the board ID, canonical path, archived path, affected desks, provenance checked, unresolved hold, test results and runner handoff. No secrets or customer records belong in that log. No publication, commit, push or live business action is performed here.

## Test evidence

- Five new registry regression tests PASS: duplicate names report both locations; case/spacing/Unicode variants fail; distinct names pass; all six playbooks and their eighteen saved consumer cases share the active file; a real validator run in an isolated checkout passes before injection and exits 1 after injecting a duplicate file.
- Thirteen desk regression tests PASS, including per-block rule provenance and all saved desk cases.
- The first new routing test run failed because the test used an incorrect fixture field and assumed all historical cases had IDs. Corrected to the actual `required_playbook_evidence` field and optional historical IDs; rerun PASS.
- Required validate.py and check_structure.py gates and the full structure suite are recorded in docs/BUILD_LOG.md after the final run. No hosted CI result is claimed.
