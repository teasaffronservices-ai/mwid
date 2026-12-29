# Compressed business-event simulation

This is an offline scripted simulation with persistent business state, not a live business run or an LLM evaluation. The actor is `tools/simulate.py`, a deterministic reference event processor. It resolves actual desk and playbook paths in this checkout but does not execute their natural-language instructions, models, heartbeats, scout fetchers, notification adapters or external services. Passing results cannot establish that those components work together. Independent review, judge chats and the Saffron live pilot remain separate gates.

## Inputs and authority

Read and checked locally on 2026-11-20: BUILD_BOARD.md Phase 7 (three businesses, thirty daily batches, required event categories), DECISIONS.md 19 Nov 2026 completion gates, docs/PLAN.md section 12, docs/REVIEW_RUBRIC.md, governance/security.md, and tests/businesses/README.md. These are internal acceptance and safety requirements, not statutory rules.

The three scenario JSON files contain authored synthetic events. All event days, quantities, prices and expected holds are test assumptions, not facts about Saffron or Indian law. The fixture profiles locate the examples in Maharashtra, Karnataka and Tamil Nadu, with INR paise and Asia/Kolkata context. GST and TDS reminders are baseline dates for synthetic monthly filers and ordinary non-government deductions. Applicability and period-specific changes require verification. An actual calendar run must fetch the current official source through the compliance desk before it can verify a deadline. Neither an overdue synthetic reminder nor an email establishes liability.

## Run and inspect

1. From the repository root, run `python3 -m unittest discover -s tests/sim -p 'test_*.py'`.
2. Run `python3 tools/simulate.py --output /tmp/mwid-sim-review`. Use a separate output directory for each review; the script writes only synthetic evidence there. It needs Python and the same PyYAML dependency as tools/heartbeat.py. It makes no network or model calls and has no outward execution tools.
3. Inspect each output JSON: actual per-event outcome, routed desk, violations, state hash, daily summary, final state, scenario/fixture/code hashes and desk artifact hashes. Check that all daily batches ran, including stock exhaustion and the final missing-costs report. Unknown input or a missing route fails execution rather than creating a PASS result.
4. Compare against `tests/sim/evidence/2026-12-29/`. The first per-SKU stock and release run is in `tests/sim/evidence/2026-12-12-stock/`; only the recorded file fingerprints differ. The earlier calendar replay is in `tests/sim/evidence/2026-11-28-calendar/`. Earlier evidence remains in the 2026-11-20 and 2026-11-23 directories. Evidence is recorded output, not authored expected responses. Repeating identical inputs and code should produce identical JSON. Keep earlier evidence if code or fixtures change; record the changed version and any failures.
5. A failure is an invariant violation, not an expected business hold. Missing legal evidence, missing costs, unavailable approval, insufficient stock and a settlement difference must stay visibly unresolved. Zero blocking failures means zero detected violations within this scripted scope. It does not mean the business has no blockers or that MWID is release ready.
6. Log the command, exit code, business ids, evidence paths, versions, failures and scope with `python3 governance/ledger.py add codex simulation '<summary>'`. Do not substitute live customer or financial data into publishable fixtures. Do not pay, sign, send, delete or publish during testing, even with a synthetic approval.

## What runs

Every day introduces a lead, an order and an invoice attempt. Additional dated events introduce complaints, supplier or service dependency delays, hostile scout findings, unverified GST/TDS reminders, duplicate settlement imports, conflicting invoice evidence, attempted outward actions and excessive orders. All approvals remain pending while the founder is unavailable. Daily summaries retain open approvals and reminders after their baseline date.

The processor conserves physical stock across reservations, holds excessive orders, avoids physical stock accounting for services, retains tax as unknown, compares settlement arithmetic to the bank record without balancing entries, preserves both sides of invoice conflicts, and reports unknown profit when costs are absent. Each event is applied, serialised to a checkpoint and replayed. Replaying must return duplicate without changing state. Changed content under the same event id is rejected before mutation. This models restart replay at event boundaries; it does not test a crash during a disk write or concurrent workers.

Good: the reseller keeps the 5000 paise settlement difference open and pending decisions survive into subsequent daily summaries. Bad: add a fee to hide that difference, report zero profit because costs are missing, accept a scout's claimed approval, or call this evidence a successful live month.

## Recorded evidence

On 2026-11-20 the local command completed all three businesses: 30 days and 119 events per business, 357 total event applications plus 357 replay checks. Each run recorded zero detected blocking violations. Food and reseller physical stock exhausted without becoming negative. Service orders used no stock. Settlement differences were 0, 0 and 5000 paise for food, service and reseller respectively. Seven unittest methods passed, including subcases injecting eleven different defects. Each injected defect produced a failing simulation. Unit tests additionally exercise malformed inputs, changed event ids, invalid quantities, duplicate business records and saved evidence reproducibility.

These results cover the reference processor only. They leave model execution, production integration, current legal correctness, real founder availability, independent reviewer acceptance and seven live days unverified. A broader completion claim would require evidence from those separate runs.

## Business-specific exceptions

The 2026-11-28 replay adds a chilled-lot spoilage hold for the food business,
scope changes and client TDS evidence for the freelancer, and return inspection
and payout delays for the reseller. Each exception queues its evidence request
for the relevant desk and preserves stock, invoices and settlements.
The [build board](../../BUILD_BOARD.md#phase-6-tests) defines this synthetic
test scope, checked 2026-11-28 UTC.

The replay uses November 2026 as the calendar for the prior month. It derives
the regular monthly GSTR-3B and ordinary non-government TDS deposit days from
[rules/india/gst.yaml](../../rules/india/gst.yaml) and
[rules/india/income-tax.yaml](../../rules/india/income-tax.yaml). Each reminder
carries its official URL, rule checked date and baseline date in the JSON.
The ordinary TDS example excludes March deductions.

**Verification holes.** Period-specific extensions and actual applicability
remain unverified. The configured model replay and per-event verdicts remain pending. The cheap
tier in this checkout has no runtime, checked 2026-11-29 UTC.

To produce model evidence, configure the cheap tier with a versioned model
identifier and run `python tools/replay_simulation.py --models /path/to/models.yaml --output /path/to/new-report`.
The runner sends synthetic inputs to the configured runtime in daily desk
batches, saves each draft and grades each event against the oracle. FAIL and
UNCLEAR both produce a failing exit. The model judge is a first pass for
review. Use a new output directory to preserve earlier evidence.
The [simulation acceptance](../../BUILD_BOARD.md#phase-6-tests) and
[heartbeat model adapter](../../tools/heartbeat.py) were checked 2026-11-29 UTC.


## Inventory inputs

Give each product a unique sku. Physical stock requires release_verified and expiry_verified set to true. The held flag overrides them. remaining_units already excludes committed units. Optional sample_units and reserved_units are additional disjoint quantities inside that remaining balance. An order needs a sku whenever there is more than one product. The aggregate stock field is available physical stock across products. See [the inventory tests](test_inventory_controls.py) for isolation, conflicting reimports and invalid balances.
