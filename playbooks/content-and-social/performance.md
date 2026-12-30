# Performance

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](../../desks/pages/founder.md).

## Purpose

Measure content outcomes and feed repeatable observations into the next planning cycle.

## Inputs

Use authorised exports keyed by post ID, publish time, platform, format, language, region, paid status and reporting window. Keep the platform definition URL, checked date and export timestamp.

## Steps

- Daily, record reach, retention, saves, shares and follows at a consistent time since publish for comparable posts. Preserve reach and views as distinct fields. For retention, record the denominator and measurement point or platform definition. Attribute follows only where the source links them to the post. Mark missing metrics unavailable and reserve zero for a measured zero.
- Reconcile duplicate records by platform and post ID. If exports disagree, preserve both and verify date range, post age, attribution window, paid inclusion and account. Record any unresolved discrepancy and exclude it from comparisons that depend on it.
- Weekly, compare like formats and objectives across similar post ages, separating paid and organic observations. Describe what differed, evidence coverage and plausible competing explanations. Draft a repeatable next test with one variable, outcome and stopping condition. Record the pattern in desk memory and route proposed shared playbook changes through the MWID automation ladder and governance workflow.
- Monthly, reconcile per-platform totals against official exports and list performance drivers, misses, evidence gaps and actions with owners. Avoid summing reach into a unique audience across posts or platforms without deduplicated audience evidence. If no data exists, deliver the measurement plan and missing access owner. Queue paid experiments or outward reporting for founder approval, and keep them pending if the founder is unavailable.

Use this literal weekly report contract. It is an internal reporting choice under docs/PLAN.md section 6, checked 2026-11-21. Monthly reports use the same fields with monthly boundaries and reconciled totals.

```text
Period | timezone | export timestamp/source | coverage/missing data
Post ID | platform | format | objective | language | paid/organic | age/window | reach | retention numerator/denominator/timepoint | saves | shares | attributed follows | definition reference
Observation | supporting post IDs | competing explanation | confidence/gaps
Next test | single variable | outcome/denominator | stop condition | owner | approval state
```

If denominator is zero or absent, the rate is unavailable. Keep counts and source definitions alongside rates. Synthetic export arithmetic: post A has 20 saves and reach 1,000, giving saves/reach = 2%; post B has saves unavailable, so no saves comparison is possible. This is a chosen analytic ratio, not a platform-defined engagement metric.

## Good output

Synthetic: A paid reel and organic reel have different measurement windows. Report each with its own denominator and propose a matched organic comparison before crediting the opening hook.

Synthetic weekly report:

```text
2026-11-16 to 2026-11-22 | Asia/Kolkata | synthetic export 2026-11-22 | two posts, B saves unavailable
A | Instagram | reel | awareness | Marathi | organic | 48 hours | 1000 | unavailable | 20 | 8 | unavailable | synthetic export fields
B | Instagram | reel | awareness | Marathi | paid | 24 hours | 2000 | unavailable | unavailable | 9 | unavailable | synthetic export fields
No hook winner | A,B | age and paid distribution differ | insufficient comparable evidence
Opening question | hook only | saves/reach at 48 hours | stop after both matched organic posts reach 48 hours | Content owner | private draft, publication pending
```

## Bad output

Total platform reach as unique people, treat unavailable saves as zero and raise ad spend because views increased.

## India specifics

Set monthly boundaries in the founder's reporting timezone, using Asia/Kolkata for India-time reports. Preserve source timestamps when translating report periods. Compare by language and state only when the export supports those segments and coverage permits a meaningful comparison.

## What to log

Record post IDs, metric definitions, denominators, export dates, revisions, test hypotheses and approval IDs. Keep raw account data private.

## Escalate to founder when

Conflicts would change a recommendation, a model or report would require unauthorised data, or action requires paid budget, publication or changes to a governed workflow.

## Sources

- MWID task inventory: `docs/TASK_INVENTORY.md` (checked 2026-11-21)
- MWID security rules: `governance/security.md` (checked 2026-11-21)
- MWID automation ladder: `governance/automation_ladder.md` (checked 2026-11-21)
