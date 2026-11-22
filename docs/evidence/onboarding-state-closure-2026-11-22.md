# State screening closure, 2026-11-22

This follow-up supersedes the Delhi and Rajasthan routing holds in the earlier
onboarding-state-gate evidence. It repairs screening, not payroll calculation.
Sources below were checked on 2026-11-22. No money, filing or outward action.

## Primary evidence

- Delhi: [Defence Estates report 2023-24](https://cdnbbsr.s3waas.gov.in/s30f46c64b74a6c964c674853a89796c8e/uploads/2025/03/20250313722768798.pdf), printed page 77, PDF page 87, section 3(b). The full PDF was downloaded and the scanned page rendered and read. It distinguishes Cantonment trade taxation from adjoining municipal non-levy. This older report supports asking for local-body evidence, never an entire-NCT payroll conclusion. Its Hindi counterpart is linked as 2023-24 on the [official report index](https://dgde.gov.in/document-category/%E0%A4%B5%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%B7%E0%A4%BF%E0%A4%95-%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%B6%E0%A4%BE%E0%A4%B8%E0%A4%A8%E0%A4%BF%E0%A4%95-%E0%A4%B0%E0%A4%BF%E0%A4%AA%E0%A5%8B%E0%A4%B0/).
- Rajasthan: [India Code notification text](https://www.indiacode.nic.in/bitstream/123456789/18855/1/rtptce%2C_2000.pdf) identifies S.O.319 and effective rescission from 2004-04-01. Official indexed text was read. Direct PDF requests timed out; the attempts are retained in the fetch JSON. The [state investor guide, 2016](https://environment.rajasthan.gov.in/content/dam/agriculture/Agriculture%20Department/gram/publications/investor_guide.pdf), printed page 12, PDF page 14, was downloaded, extracted and visually checked as the official alternative confirming repeal of the tax. The parent Act is not described as repealed. Historical arrears and unrelated local charges remain outside this screening exemption.

Fetch sizes, SHA256 digests, page numbers and unsuccessful direct routes are
in onboarding-state-closure-fetch-2026-11-22.json. Targeted current official
searches found no newer operative replacement for these screening conclusions.
Absence of a search result is not itself evidence of exemption.

The third spot check re-fetched the Odisha replacement Act on 2026-11-22.
All three pages were extracted; commencement and savings match the canonical
rule and its boundary tests. The digest matches the earlier evidence. No new
payroll amount is introduced. The fetch JSON retains this result.

## Acceptance accounting

The reopened review contains seven checks: individually official levy sources,
Odisha effective-period routing with arrears preserved, sourced Delhi, Punjab,
Uttar Pradesh and Rajasthan entries, and an official-source regression test.
All seven are represented by the registry and tests. Existing sources are
preserved with their dates. Delhi gathers evidence because local scope matters;
the review did not require inventing a statewide exemption.

The original acceptance has three asks: questionnaire depth, reachable branches
and three sample businesses. The saved questionnaire has 78 questions;
tests/onboarding exercises all question IDs and the saved business selectors.
No new destination field is needed: the workplace local body is part of the
existing professional_tax answer and its existing profile destination.

## Behaviour and failure handling

The public status API returns the decision, named rules and issues. It checks
primary authority, verification window and effective period. Unknown, malformed,
secondary, conflicting or expired evidence holds the affected question and names
the Tax owner. The Boolean compatibility wrapper remains available. No second
state list was introduced. No deductions, rates or filing dates are inferred
from an evidence-collection flag.

Good, synthetic: a Delhi kitchen has Rs 45,000 payroll. Ask for its workplace
local body and existing evidence; propose no deduction. Bad: treating that
payroll as taxable throughout Delhi or skipping the question using a generic
web guide. A Rajasthan historic notice stays with Tax even when the current
employer question skips. Founder absence preserves that hold.

The full baseline run exposed broken existing integration: missing Tax ownership,
an omitted effective-period guard, missing effective-date validation and a
heartbeat path that bypassed the documented retained-review script. These are
repaired together. The daily job now calls the existing recheck script, with its
authority checks, retained failure evidence and unchanged legal dates. Prior
source-sampling helpers remain compatible with their saved tests.

Use docs/RULE_RECHECK.md for the recurring review template, word cap and worked
rupee example. Log rule names, dated evidence references, routing result, failed
checks, retests and owner through governance/ledger.py. No employee data in logs.

Builder self-review is not independent acceptance. Hosted CI, installed Mac
runner activation, the three remote commits and live business operation remain
outside this local repair. Test results are recorded in BUILD_LOG.md.
