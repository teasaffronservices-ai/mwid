# GST

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](../../desks/pages/founder.md).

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

### Rule lookup and filing decision

Open `rules/india/gst.yaml`. Resolve each quoted rule by exact `rule` name. Carry value, source, checked and next_check into the private workpaper. Confirm GSTIN, state, tax period, active status and monthly, QRMP or composition scheme from portal evidence. Do not infer scheme from turnover. A stale rule, missing source or conflicting notification creates an accountant verification task. Check current period extensions before calling any baseline a confirmed deadline.

| Scheme | Rule names to read | Work to prepare |
|---|---|---|
| Monthly regular | `Monthly GSTR-1 baseline`, `Monthly GSTR-3B baseline` | Sales register, credit reconciliation and draft returns |
| QRMP | `Quarterly GST return baseline`, `QRMP jurisdiction groups`, `QRMP monthly payment baseline` | Quarter returns plus monthly payment workpapers; optional IFF only after checking portal guidance |
| Composition | `Composition turnover limits`, `Composition service alternative`, `Composition filing calendar` | Confirm election and eligibility; CMP-08 and annual GSTR-4, rather than regular returns |

Composition check: verify activity, preceding PAN-wide turnover, states, interstate outward supplies, excluded goods and supply channels against current section 10 and notifications. Do not reject all electronic commerce sellers using an old blanket prohibition. Confirm amended channel conditions with the accountant. Read `Composition credit and collection restriction`. No input credit and no collection of GST from customers under composition; prepare a bill of supply. A small service business is not automatically in the goods composition scheme. Do not quote a composition rate until its category is verified.

### Dispatch and registration

Use the decision tree in `registrations-and-licences.md` and these exact rules: `E-invoice threshold amendment`, `E-way bill Rule 138 threshold`, `E-way bill ordinary cargo validity`. Record supplier, recipient, origin/destination, consignment value including tax, invoice/challan, reason, transporter and vehicle. Allocate generator responsibility to the registered person causing movement, or the transporter where the rule requires; confirm before release. Search existing IRN or EWB before retrying. Example, synthetic: INR 72000 goods consignment exceeds the central EWB baseline. Tax must check intrastate state exemptions, document, generator and portal validity before Operations releases it; weight alone cannot decide applicability.

### Missed GSTR-3B recovery

For 'When is my GSTR-3B due this month and what if I miss it?', resolve whether 'this month' means filing month or tax period. Give the baseline for the confirmed scheme, plus extension-check status. For a monthly filer asking on 21 November 2026 about October, the baseline was 20 November 2026 from `Monthly GSTR-3B baseline`; no authenticated extension check has been performed in this example. QRMP October has a monthly payment baseline instead of an October GSTR-3B return.

Read `GSTR-3B daily late fee`, `GSTR-3B late fee caps` and `GST delayed payment interest`. Reconcile the actual due date, filing date, payment dates, nil status, preceding turnover, cash/credit ledgers and waivers. Calculate each Act's fee separately, applying its cap, and interest on the legally determined unpaid base. Have the accountant verify current Rule 88B and cash-ledger relief before finalising. Never treat a portal zero as proof there is no liability. Synthetic arithmetic only: an accountant-confirmed interest base of INR 10000 outstanding for 10 days gives 10000 x 0.18 x 10 / 365 = INR 49.32 before statutory rounding; it is not a tax demand. Draft recovery, reconcile portal computation, obtain approval and preserve the acknowledgement. Late filing may also restrict subsequent returns or credit; route the portal blocker immediately without inventing a penalty.

## Good output

Synthetic: An October monthly filer asks on 21 November when to file. Give the 20 November baseline and unverified extension status, quantify late fee and interest only after nil status, turnover and cash-base checks, and prepare a recovery pack for approval.

## Bad output

Tell every taxpayer GSTR-3B is due on the twentieth, charge interest on gross sales, or use the old GSTR-4 April date for the current year.

## India specifics

Use the named rules in `rules/india/` with jurisdiction, operative period, checked date and next_check. Confirm current amendments and extensions before final advice. Where a primary fetch fails, preserve the failure and try the official alternative recorded in `docs/evidence/tax-repair-2026-11-21.json`; an indexed excerpt is not a full statutory verification. State and municipal obligations require their own dated authority. Keep workpapers and taxpayer identifiers private.

## What to log

Record entity and registration references, period, source versions, reconciliations, open exceptions, approval and acknowledgement. Keep identifiers and workpapers private.

Record rule name/path, checked and next_check, applicable period and entity, baseline versus verified override, assumption versus fixture fact, calculation inputs and reviewer, next owner and receipt. Use `python3 governance/ledger.py add tax-and-compliance prepared "Private workpaper reference; obligation; period; approval pending; next owner"`. Keep taxpayer IDs, bank details and credentials out of shared logs.

## Escalate to founder when

Credit or liability is disputed, a notice or dispatch is at risk, or filing, signing or payment is required.

## Sources

- MWID task inventory and internal cadence: `docs/TASK_INVENTORY.md` (checked 2026-11-21)
- MWID security and approval policy: `governance/security.md`, `governance/permissions.yaml` (checked 2026-11-21)
- MWID GST rules and their authority URLs: `rules/india/gst.yaml` (checked 2026-11-21)
- MWID income-tax rules and their authority URLs: `rules/india/income-tax.yaml` (checked 2026-11-21)
- MWID state rules: `rules/india/state.yaml` (checked 2026-11-21)
- MWID business registration rules: `rules/india/business.yaml` (checked 2026-11-21)
- Repair fetch evidence and alternatives: `docs/evidence/tax-repair-2026-11-21.json` (checked 2026-11-21)
