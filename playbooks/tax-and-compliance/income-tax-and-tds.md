# Income Tax and TDS

## Purpose

Assemble reviewable withholding, advance tax and income tax workpapers.

## Inputs

Use permission-scoped ledgers, contracts, payee evidence, filed statements, challans and approved 26AS and AIS summaries. Keep taxpayer data private.

## Steps

- Monthly, classify payments by entity, payee, nature, dates and cumulative value. Ask the accountant to verify the operative provision, trigger, rate, threshold and any certificate before calculating deductions. Reconcile amounts already withheld and deposited. Queue any deposit for founder approval and authorised payment.
- Quarterly, reconcile draft TDS statements to the payment ledger, deposit references and corrections. Prepare the certificate roster against the reconciled statement. Obtain approval for the exact filing or release and record acceptance or rejection evidence.
- For advance tax, document projected income, assumptions, eligible offsets and verified prior deposits. Have the accountant confirm applicability and instalment dates. Separate forecast from actual and route reminders against verified dates. Do not schedule or make a payment.
- Quarterly, compare 26AS and AIS to the books and statement evidence. Record duplicates, mismatches and items awaiting confirmation. A portal summary alone does not resolve an unexplained difference. Ask the source owner and accountant for disposition.
- At year-end, assemble entity details, financial statements, reconciliations, statements and carry-forward evidence. Obtain accountant confirmation of return form, period, unanswered questions and obligations. Keep filing or outward sharing pending until explicitly approved. If evidence or the founder is unavailable, flag the blocker and preserve the workpaper version.

## Good output

Synthetic: A deposit reference appears twice in the export. Preserve both rows, reconcile against the challan and hold the affected statement until the reviewer confirms the allocation.

## Bad output

Apply last year's rate to every vendor and file before reconciling deposits.

## India specifics

Record financial year, assessment context confirmed by the accountant, entity and jurisdiction. Portal verification gaps: https://www.incometax.gov.in/ and https://www.tdscpc.gov.in/ were inaccessible on 2026-11-20. Leave current rates, thresholds and deadlines unverified until checked.

## What to log

Record obligation, period, dated rule reference, source IDs, variance, reviewer, approval and available receipt.

## Escalate to founder when

An obligation, classification or amount is disputed, a verified deadline is at risk, or sharing, filing or payment is requested.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID operating plan: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/PLAN.md (checked 2026-11-20)
