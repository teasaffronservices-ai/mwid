# Paid Ads

## Purpose

Prepare campaign launches and control exposure against founder-approved limits.

## Inputs

Use the campaign brief, authorised platform exports, asset rights, conversion definition, currency and approved spend and pause conditions.

## Steps

- Draft Meta, Google or marketplace campaigns with account, objective, audience geography, placements, assets, destination, tracking verification, budget, start and end, and rollback owner. Verify destination and conversion on a test path before seeking launch approval.
- Daily, reconcile billed spend with the delivery report, including timezone, credits and pending conversions. Calculate spend per confirmed result for a matched window. If outcomes are missing or zero, show spend and mark the ratio unavailable. If data is stale or exports disagree, raise an exception and use only the approved fallback.
- Apply auto-pause only if an active approval specifies account, campaign, trigger and action. Check current campaign state before changing it, verify the receipt and escalate if the state is ambiguous. Leave resumption or increases pending approval. When the founder is unavailable, preserve the approved cap and trigger while holding new changes.
- Weekly, compare matched placements and audiences for declining response and rising frequency or cost. Check tracking or stock disruptions first. Draft a replacement creative and controlled comparison if the signal survives those checks.
- Propose reallocations with current and proposed caps, aggregate exposure, marginal result evidence, risk and rollback conditions. Hold any spend change until approved.

## Good output

Synthetic: The reporting feed is stale, so cost per result is unavailable. Verified billing crossed the active pause trigger, so pause the scoped campaign and record the receipt.

## Bad output

Raise the budget because reported conversions rose after the attribution window changed.

## India specifics

Report India campaign windows in Asia/Kolkata when that is the account reporting zone. Record INR where billed in INR. Check delivery promises against serviceable regions and review vernacular creative with a fluent reviewer.

## What to log

Record campaign and version IDs, export dates, confirmed spend and result basis, active approval, pause state and confirmation receipt.

## Escalate to founder when

Spend or campaign scope changes, authority is missing, billing conflicts with delivery, or the platform fails to confirm a pause.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-20)
- Time Zone Database Asia data: https://raw.githubusercontent.com/eggert/tz/main/asia (checked 2026-11-20)
