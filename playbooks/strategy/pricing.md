# Pricing

## Purpose

Maintain comparable unit economics and prepare reversible price and promotion decisions.

## Inputs

Use permission-scoped SKU or service records, purchase costs, discounts, invoices, returns and settlement statements. Keep dates, units, currency, channel and references. Ask the owning desk for reconciled summaries where required.

## Steps

- Monthly, define a sellable unit by SKU, pack or service scope. Build net realised revenue from actual sales less refunds and merchant-funded discounts, excluding tax amounts confirmed by Finance. Allocate variable landed cost, fulfilment, commissions and return costs to the same sales cohort. Avoid counting costs again if they were already deducted in a settlement-based input.
- Calculate contribution per unit as matching net revenue less matched variable costs, divided by units on the chosen basis. Show the basis and reconcile the numerator to the input records. Use actual invoices and settlements where available. For no sales, missing costs or incompatible cohorts, label contribution unknown and keep provisional estimates visibly separate.
- Quarterly, draft a price test with a hypothesis, comparable audience and channel, baseline, test window and measures for contribution, refunds and conversion. Define a founder-approved exposure limit and rollback trigger. Record seasonal or promotion overlap and avoid claiming a causal result when the comparison is compromised.
- Prepare discount guardrails from the founder-approved minimum contribution, eligible products, stacking rules, validity, budget and approval owner. Verify the combined effect of concurrent offers against the floor, including seller-funded rebates. If costs disagree or the floor is absent, hold the recommendation until Finance and the founder confirm it.
- Queue every live change and spend for the exact approval. If the founder is unavailable, keep the existing terms and flag any expiring proposal.

## Good output

Synthetic: The proposed coupon stacks with a marketplace rebate. The reconstructed seller settlement and cost sheet do not yet reconcile, so hold the coupon and ask Finance to confirm which party funds the rebate.

## Bad output

The list price rose, so margin improved. Enable a sale on every SKU.

## India specifics

Show INR for INR-denominated inputs and preserve original currency for cross-border fees. Confirm whether displayed prices and settlements include GST with the Tax desk. GST verification hole: https://www.gst.gov.in/ could not be fetched on 2026-11-19. Leave applicability and rate assumptions open pending verified evidence.

## What to log

Record calculation period and versions, cost gaps, hypothesis, proposed floor and stacking assumptions, approval ID and result or rollback reference.

## Escalate to founder when

An offer breaches a floor, incurs money, changes live terms, has uncertain tax treatment, or depends on unreconciled costs.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-19)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-19)
- MWID operating plan: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/PLAN.md (checked 2026-11-19)
