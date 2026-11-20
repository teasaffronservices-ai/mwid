# GST

## Purpose

Prepare reconciled GST workpapers and identify filing and dispatch blockers.

## Inputs

Use the entity and registration profile, authorised sales and purchase summaries, filed returns, portal exports, invoice evidence and dated official applicability records.

## Steps

- For each GST registration and reporting period, establish filing scheme and verified obligations. If status or period is uncertain, mark applicability unknown and ask the accountant for the registration and portal evidence.
- Prepare the GSTR-1 sales register from invoices, credit notes, amendments and cancellations. Group by registration and period, compare source totals to the ledger and flag missing identifiers, place of supply and conflicting statuses. Maintain an exception list with document ID, owner and disposition.
- Match purchase entries to GSTR-2B using supplier identity, document reference, date and tax amount. Separate matched, unmatched, duplicated and amended records. Ask the reviewer to confirm eligibility and period before treating matched tax as claimable. Keep disputed credit out of the proposed claim until resolved.
- Prepare the GSTR-3B workpaper from reconciled outward tax, eligible credit, reversals, earlier adjustments and payment evidence. Show the bridge from ledger to draft return and retain the open exceptions. Obtain approval for the exact return version. Refer filing and payment to the authorised filer and founder respectively, and reconcile portal acknowledgement and ledger after submission.
- For e-invoice or e-way bill events, verify applicability before dispatch. Prepare data from the approved commercial document and check for an existing reference before generation or retry. Use only the approved workflow with an authorised operator. If status is ambiguous, check the portal record before resubmitting. Route exceptions before dispatch.
- Prepare the annual pack by reconciling filed period returns, annual ledger and amendments for each registration. For notices, verify the portal reference and service date, assemble evidence against each allegation and draft a reply for review. While the founder is unavailable, keep unreconciled or unapproved filings and replies pending and escalate deadlines privately.

## Good output

Synthetic: A supplier invoice is unmatched in GSTR-2B. Put it on the exception list and keep it out of the proposed credit until reconciled.

## Bad output

Claim every purchase invoice as credit, recreate a document after a timeout and submit the return without approval.

## India specifics

Record supplier and recipient states and facts relevant to place of supply. GST portal verification gap: https://www.gst.gov.in/ was inaccessible on 2026-11-20. Retrieve the applicable official rule and portal status before using rates, thresholds or dates.

## What to log

Record entity and registration references, period, source versions, reconciliations, open exceptions, approval and acknowledgement. Keep identifiers and workpapers private.

## Escalate to founder when

Credit or liability is disputed, a notice or dispatch is at risk, or filing, signing or payment is required.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID operating plan: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/PLAN.md (checked 2026-11-20)
