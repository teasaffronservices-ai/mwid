# Income Tax and TDS

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](../../desks/pages/founder.md).

## Purpose

Assemble reviewable withholding, advance tax and income tax workpapers.

## Inputs

Verification hole: tds-transition. See `HOLES.md` for owner, official alternative, evidence and closure condition.

Use permission-scoped ledgers, contracts, payee evidence, filed statements, challans and approved 26AS and AIS summaries. Keep taxpayer data private.

## Steps

- Monthly, classify payments by entity, payee, nature, dates and cumulative value. Ask the accountant to verify the operative provision, trigger, rate, threshold and any certificate before calculating deductions. Reconcile amounts already withheld and deposited. Queue any deposit for founder approval and authorised payment.
- Quarterly, reconcile draft TDS statements to the payment ledger, deposit references and corrections. Prepare the certificate roster against the reconciled statement. Obtain approval for the exact filing or release and record acceptance or rejection evidence.
- For advance tax, document projected income, assumptions, eligible offsets and verified prior deposits. Have the accountant confirm applicability and instalment dates. Separate forecast from actual and route reminders against verified dates. Do not schedule or make a payment.
- Quarterly, compare 26AS and AIS to the books and statement evidence. Record duplicates, mismatches and items awaiting confirmation. A portal summary alone does not resolve an unexplained difference. Ask the source owner and accountant for disposition.
- At year-end, assemble entity details, financial statements, reconciliations, statements and carry-forward evidence. Obtain accountant confirmation of return form, period, unanswered questions and obligations. Keep filing or outward sharing pending until explicitly approved. If evidence or the founder is unavailable, flag the blocker and preserve the workpaper version.

### Named rule workpapers

Read `rules/india/income-tax.yaml`: `TDS transition`, `ITR transition`, `TDS deposit baseline`, `TDS quarterly statements baseline`, `Resident contractor TDS`, `Resident professional TDS`, `Resident goods purchase TDS`, `TDS default interest`, `Advance tax applicability`, `Advance tax instalments`, `ITR category baseline`. Copy the applicable rule value, checked date and source into each row; refresh if next_check has passed and check period extensions. Legal disputes go to Legal and the accountant. Do not infer taxpayer status from a brand name.

Supplier workflow: classify pure goods, job work, professional/technical service, rent, commission, salary or non-resident before selecting a rule. Record payee residency, PAN validation privately, payer type, preceding-year turnover, credit date, payment date, year-to-date vendor total, invoice components and valid lower/nil certificate. Confirm definitions of designated/specified payer in section 402. Small individuals can fall outside ordinary payer scope yet trigger the separate large-payment provision; do not treat that as blanket exemption. Foreign API bills and mixed invoices require accountant review, not resident service rates. A pure goods purchase is not automatically a contractor payment. Send cash-and-payments the proposed gross, TDS and net, retaining founder approval for payment.

| Voucher | Nature and payer scope | Earlier trigger and Act | Rule name and source checked | Base and cumulative total | Proposed TDS and net | Deposit/statement dates | Exception and owner | Approval/receipt |
|---|---|---|---|---|---|---|---|---|
| Synthetic C1 | Resident company contractor; designated payer confirmed | 2026-11-10 credit, new Act | Resident contractor TDS, checked 2026-11-21 | INR 60000, scope confirmed | INR 1200, INR 58800 | Derive from deposit/statement rules | Accountant checks classification | Pending; no payment |

Use new section/table and current portal form for the new period; old-period corrections retain old framework. Ordinary November deduction baseline is 7 December, quarter ending December statement baseline is 31 January following, from the named rules. Do not reuse the old resident non-salary form merely because dates match. Challan-cum-statement cases follow their own workflow. After filing, reconcile accepted statement and challans, then prepare prescribed certificates using current form and issuance deadline verified by accountant; do not release a certificate from an unreconciled draft.

Advance tax: estimate annual tax under the chosen regime, subtract eligible credits and compare with `Advance tax applicability`. Use cumulative target in `Advance tax instalments` minus verified prior advance payments, never add the percentages as separate amounts. Synthetic: estimated net annual tax INR 100000, prior advance payments INR 45000, December target INR 75000, additional proposal INR 30000. Eligible presumptive taxpayers use the rule's single-instalment branch only after confirmation. Reforecast uncertain income, label assumptions and route shortfall interest for accountant computation.

ITR: separate income year, old assessment year/new tax year, company/audit status and transfer pricing before applying `ITR category baseline`. July is not universal. Check annual extensions, audit-report dependency and exact current form with the accountant. Assemble financials, AIS/26AS, TDS certificates, tax payments, losses and reconciliations. A missing certificate does not prove the customer's short payment was TDS. Keep disputes open with owner and next evidence. Missed dates trigger a recovery pack using `TDS default interest` or accountant-verified ITR remedies; do not pay or file silently.

## Good output

Synthetic: C1 has verified designated payer and resident company contractor status. Show gross INR 60000, proposed deduction INR 1200 and net INR 58800 with the named rule and trigger date. Accountant checks invoice base and certificate; founder payment remains pending.

## Bad output

Treat a goods supplier as a contractor, apply a resident rate to a non-resident API vendor, or mark an unexplained INR 1000 invoice shortfall as TDS.

## India specifics

Use the named rules in `rules/india/` with jurisdiction, operative period, checked date and next_check. Confirm current amendments and extensions before final advice. Where a primary fetch fails, preserve the failure and try the official alternative recorded in `docs/evidence/tax-repair-2026-11-21.json`; an indexed excerpt is not a full statutory verification. State and municipal obligations require their own dated authority. Keep workpapers and taxpayer identifiers private.

## What to log

Record obligation, period, dated rule reference, source IDs, variance, reviewer, approval and available receipt.

Record rule name/path, checked and next_check, applicable period and entity, baseline versus verified override, assumption versus fixture fact, calculation inputs and reviewer, next owner and receipt. Use `python3 governance/ledger.py add tax-and-compliance prepared "Private workpaper reference; obligation; period; approval pending; next owner"`. Keep taxpayer IDs, bank details and credentials out of shared logs.

## Escalate to founder when

An obligation, classification or amount is disputed, a verified deadline is at risk, or sharing, filing or payment is requested.

## Sources

- MWID task inventory and internal cadence: `docs/TASK_INVENTORY.md` (checked 2026-11-21)
- MWID security and approval policy: `governance/security.md`, `governance/permissions.yaml` (checked 2026-11-21)
- MWID GST rules and their authority URLs: `rules/india/gst.yaml` (checked 2026-11-21)
- MWID income-tax rules and their authority URLs: `rules/india/income-tax.yaml` (checked 2026-11-21)
- MWID state rules: `rules/india/state.yaml` (checked 2026-11-21)
- MWID business registration rules: `rules/india/business.yaml` (checked 2026-11-21)
- Repair fetch evidence and alternatives: `docs/evidence/tax-repair-2026-11-21.json` (checked 2026-11-21)
