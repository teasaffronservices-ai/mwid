# Inventory and Production

## Purpose

Maintain usable stock, plan production and retain batch traceability.

## Inputs

Use authorised stock, movement, demand, production and quality summaries with SKU, lot, location, unit and time. Use approved reorder settings and product specifications.

## Steps

- Daily, reconcile opening stock, receipts, issues and adjustments to the latest count. Separate reserved, quarantined and expired lots from usable stock. For missing or conflicting counts, identify the affected lot and ask the location owner for a recount before planning from it.
- Compare usable stock plus confirmed inbound against committed demand and the approved reorder setting. Report the expected shortfall date and the evidence behind it. If the setting is missing, show observed cover and request a decision. A reorder alert authorises no purchase.
- Weekly, draft batch plans from confirmed demand, usable inputs, approved recipes or bills of material, capacity and expected yields. Include lot allocation, changeovers, quality gates, responsible owner and recovery options. Queue the proposed plan and any spend for approval.
- Record expiry, wastage and shrinkage with lot, quantity, unit, reason and owner. Distinguish recorded waste from unexplained variance. Suggest eligible lot picking by earliest verified expiry where allowed by the product rules. Hold disposal and stock write-offs for approval.
- For each batch, record input lots, output lots, quantities, checks and disposition. When checks fail or evidence is missing, route the lot for quarantine under the approved process and hold release. If the founder is unavailable, keep the exception and downstream commitments visible.

## Good output

Synthetic: The count includes a quarantined lot. Exclude it from usable stock, flag the resulting shortage and send the draft batch plan for approval.

## Bad output

Count quarantined units as available and release a batch with no test result.

## India specifics

For food, use the approved product specification and ask the compliance owner to verify applicable FSSAI requirements before deciding release, expiry or disposal. FSSAI verification gap: https://www.fssai.gov.in/ could not be fetched on 2026-11-20.

## What to log

Record SKU and lot, source dates, movement reconciliation, proposed plan, quality evidence, exception owner and disposition approval.

## Escalate to founder when

A lot could be unsafe, shrinkage is unexplained, a shortage threatens delivery, or spend, release or disposal requires approval.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-20)
