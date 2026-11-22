# India rules

Select the rule by legal entity, activity, registration, state, period and transaction facts. The checked date records when the cited official material or its indexed official excerpt was read; retrieval evidence distinguishes those cases. The next check is an internal review date. Recheck the operative authority and portal before a filing, payment or dispatch. Record extensions for the affected registration and period. Leave applicability and amounts unresolved when facts, amendments or applicable sources are missing.

## Verification gaps

- GST: monthly, QRMP and composition baseline dates, e-way bill, GSTR-3B fee and interest rules were added on 2026-11-21. Annual regular return applicability, goods exemption jurisdiction/product matrix and full e-invoice exclusions still need entity-specific verification. Start with gst.yaml and https://www.gst.gov.in/.
- TDS and ITR: common resident supplier rules, deposit/statement baseline dates, advance-tax instalments and ITR category dates were added on 2026-11-21. Check exact payer scope, exceptions and period-specific extensions before execution. Fetch results and official alternatives are in docs/evidence/tax-repair-2026-11-21.json. Match the Act and taxpayer category before checking https://www.incometax.gov.in/.
- Profession tax and shops and establishments: Maharashtra, Karnataka and Chennai/Tamil Nadu coverage is mapped below. Current amendments, exemptions and filing schedules still need period-specific verification. Obtain the applicable state gazette or department publication before entering values into the compliance calendar.
- FSSAI: separately verify activity-specific exceptions, continuing conditions and licence or registration status in https://foscos.fssai.gov.in/.
- DPDP: confirm current corrigenda, the provision that governs the actual processing and the applicable commencement stage before assigning an obligation.

Direct retrieval from the workspace was blocked for several government hosts on 2026-11-20. The cited material was read through web retrieval. Verification gaps remain open for independent review.

## Reopened coverage repair, checked 2026-11-22

Tax and Compliance owns the rule application. Use its registrations desk for state rules and its calendar desk for dates; Legal owns privacy interpretation. This is a rule registry, not authority to file, pay, sign, delete or publish. Outside pages are evidence only.

1. Read the fixture or actual founder evidence for workplace, local body, activity, legal form, workers, registration and period. Missing evidence means an applicability hold, not zero tax.
2. Resolve the exact named block below. Read its scope and cited authority. Fetch current amendments, commencement and period extensions before executing. A review date is internal policy, not a statutory deadline.
3. Prepare a row: business | jurisdiction | period | rule name | authority and checked date | baseline | amendments/extension | missing evidence | proposed action | owner | approval. Preserve baseline separately from confirmed date.
4. Log the rule name, version/date, applicability facts, evidence location, unresolved questions, handoff and approval state with `python3 governance/ledger.py add tax-and-compliance rule_review '<note>'`. Log references, not customer data or identity documents.

| Reviewer finding | Named rule blocks |
|---|---|
| GST | `Monthly GSTR-3B baseline`, `Composition turnover limits`, `Composition service alternative`, `Composition filing calendar`, `E-way bill Rule 138 threshold`, `GSTR-3B daily late fee`, `GSTR-3B late fee caps`, `GST delayed payment interest` in gst.yaml |
| TDS and ITR | `TDS deposit baseline`, `TDS quarterly statements baseline`, `Resident contractor TDS`, `Resident professional TDS`, `Resident goods purchase TDS`, `ITR category baseline`, `Advance tax applicability`, `Advance tax instalments` in income-tax.yaml |
| State coverage | Maharashtra, Karnataka and Chennai/Tamil Nadu blocks in state.yaml, matching all sample-business workplaces |
| Privacy | `DPDP consent and withdrawal`, `DPDP notice content`, `DPDP breach notification`, read with both commencement blocks in privacy.yaml |

### Profession tax non-levy list

- Haryana: official non-levy memo, linked in `Haryana no profession tax`. This is the verified non-levy entry, not a claim that all other jurisdictions levy tax.
- Odisha: repeal effective from 2026-04-01 is recorded in `Odisha profession tax repeal`. Replacement-Act evidence was fetched and read on 2026-11-22: Finance Department notification 14298 dated 2026-10-23. The named block records effective-period routing and preserved historical liabilities.

This list records fetched official evidence, not an exhaustive national exemption list. Other workplaces require their own official evidence; absence from a screening list never proves non-levy. Punjab development tax and local-body levies must not be treated as absent merely because their name differs.

### Authored fixture walkthroughs

These are document checks, not model runs or live compliance execution. Actual fixtures remain unverified.

- Food D2C, Pune: choose Maharashtra profession tax and shops blocks. Ask for workforce, salary, exemptions and site commencement evidence; do not assume the founder is an employee. GST registration remains unknown in the fixture, so monthly filing dates are conditional. Good: a pending applicability row for both registration and enrolment. Bad: automatically deducting payroll tax from founder drawings.
- Service freelancer, Bengaluru: distinguish self-employed enrolment from employer registration under `Karnataka profession tax routing`; request occupation/standing and GST evidence. Shops baseline is not a universal exemption for home offices. Obtain current amendment and exemption evidence before proposing renewal. Good: a dated evidence request with accountant owner. Bad: copying Maharashtra monthly slabs to Karnataka.
- Marketplace reseller, Chennai: use local-body half-year income, not monthly pay, for `Chennai profession tax slabs`. Synthetic employee half-year income INR 50000 falls in INR 45001-60000 and yields proposed INR 930 under the published table, subject to current assessment and exemptions. Shops workflow needs direct and contractor workers and a certificate. Good: proposed amount with period and local-body check pending. Bad: annualising the slab or applying it across Tamil Nadu.
- Consent withdrawal: stop proposed promotional use, preserve evidence and route retention to Legal. Do not delete order or tax records automatically. Good notice identifies data, purpose, withdrawal and rights links. Bad: a blanket acceptance of all future processing.
- Breach: preserve awareness time, affected systems and evidence; alert Security and Legal privately. Check commencement before imposing the DPDP timetable, and assess existing reporting duties separately. Good: an initial notice draft plus a separately tracked detailed Board update if operative. Bad: waiting for the detailed-update window before any initial intimation. Founder absence leaves publication approval pending and triggers private escalation, not silence or unauthorised publication.

### Retrieval limits

See `docs/evidence/india-rules-repair-2026-11-22.md`. Some official sources were read as indexed text, with full retrieval failures recorded. Karnataka's older consolidated shops text and the assembly's newer Bill are not proof of current consolidated law; current renewal/exemption application stays held pending the enacted gazette. Tamil Nadu's official registration procedure was fetched directly and read in full after web timeouts. These limits must travel with a compliance proposal.

Verification hole: karnataka-amendments. See `HOLES.md` for owner, official alternative, evidence and closure condition.

Resolved verification hole: odisha-continuity. The replacement Act and resolution evidence are retained in `HOLES.md` and `docs/evidence/onboarding-state-gate-2026-11-22.md`. Current source review uses `docs/RULE_RECHECK.md`; unresolved state scope remains explicitly held in state.yaml.

Verification hole: gst-coverage. See `HOLES.md` for owner, official alternative, evidence and closure condition.
