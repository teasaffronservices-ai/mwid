# Analytics

## Purpose

Reconcile acquisition evidence, calculate spend recovery and keep experiment decisions auditable.

## Inputs

Use approved summaries of channel spend, order or CRM outcomes, campaign identifiers, customer cohorts, returns and matched contribution. Retain reporting windows, definitions and source dates.

## Steps

- Weekly, reconcile records by stable order or lead ID. Match available acquisition touchpoints using the documented attribution rule and window. Preserve assisted touches separately, classify unidentified journeys as unknown and keep platform estimates out of deduplicated totals. If sources conflict, verify identifiers, timestamps and attribution windows with their owners.
- Monthly, calculate acquisition cost as eligible acquisition spend divided by verified new customers on the same cohort basis. State included spend and period. With no confirmed new customers or incomplete data, report spend and leave the ratio unavailable. For payback, accumulate cohort contribution net of refunds and variable costs and report the first observed period where it covers the cohort's acquisition spend. If it has not crossed, report observation cutoff and any forecast separately.
- When running an experiment, log the hypothesis, eligible population, assignment rule, primary measure, stopping criterion, decision threshold and start date before exposure. On completion, record coverage, missing data, changes and confounding events. Recommend adopt, iterate or stop with evidence. Do not treat a confounded result as causal.
- With no data, specify missing fields and source owners. If evidence conflicts, hold affected decisions pending reconciliation. Keep spend and production changes pending when approval is absent, including when the founder is unavailable. Route shared automation proposals through the approved workflow.

## Good output

Synthetic: A platform and CRM both claim the same order. Count the order once in the reconciled report, preserve both claims and leave attribution unknown until timestamps can be verified.

## Bad output

Sum platform conversions and use gross order revenue to claim payback.

## India specifics

Use consistent India reporting windows and denominated currency. Ask Finance for the dated conversion basis before combining INR with foreign-currency spend. Break out regions and languages when supported by evidence.

## What to log

Record source dates, cohort definitions, missing coverage, formulas and inputs, experiment version, result and decision or approval ID.

## Escalate to founder when

A funding or spend decision relies on unreconciled results, access would exceed permissions, or an experiment needs founder approval.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-20)
